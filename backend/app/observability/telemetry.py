"""Performance telemetry for the ClinicalIQ LangGraph service.

Implements the contracts in ``langgraph_agent_performance_spec.md`` (schema 1.0):

* One structured JSON event per line on stdout (CloudWatch Logs on Lambda).
* Execution / node-attempt / model-call / tool-call correlation through
  context variables, so parallel agents share one execution without state plumbing.
* Monotonic clocks for durations, UTC timestamps for correlation.
* Idempotent event IDs (``<operation_id>:<event_type>``) so a retried sink can dedupe.
* Missing token usage is reported as *unknown*, never as zero.
* Per-request and per-day cost budgets.
* Telemetry never fails the agent: every emit is wrapped and swallowed.

Langfuse stays the trace/eval viewer (see ``langfuse_client.py``); this module is the
source of operational metrics.
"""
from __future__ import annotations

import re
import asyncio
import contextvars
import functools
import json
import logging
import sys
import threading
import time
import uuid
from contextlib import asynccontextmanager, contextmanager
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Optional

from app.config import get_settings

SCHEMA_VERSION = "1.0"
AGENT_NAME = "clinicaliq"
GRAPH_VERSION = "1"  # bump when the node topology in orchestrator.build_graph changes

# ── Versioned price table ─────────────────────────────────────────────────────
# (input, output) USD per 1K tokens. Values were migrated unchanged from
# agents/utils.py; verify them against current provider pricing before relying on
# cost numbers for billing. Bump PRICE_TABLE_VERSION whenever a value changes.
PRICE_TABLE_VERSION = "v2-bedrock-ids"
PRICE_PER_1K: dict[str, tuple[float, float]] = {
    "claude-haiku-4-5-20251001": (0.001, 0.005),
    "global.anthropic.claude-haiku-4-5-20251001-v1:0": (0.001, 0.005),
    "claude-haiku-3-5": (0.00025, 0.00125),
    "claude-sonnet-4-5": (0.003, 0.015),
    "claude-sonnet-4-6": (0.003, 0.015),
    "claude-opus-4-5": (0.015, 0.075),
    "gpt-4o-mini": (0.00015, 0.0006),
    "gpt-4o": (0.005, 0.015),
}
# Bedrock ids (e.g. "us.anthropic.claude-haiku-4-5-20251001-v1:0") are normalised to the
# plain model id before lookup, so any inference-profile prefix prices the same.
# Used only so budgets stay conservative for unpriced models; flagged as not known.
FALLBACK_PRICE_PER_1K = (0.001, 0.003)


# ── Errors ────────────────────────────────────────────────────────────────────

class BudgetExceeded(Exception):
    """Raised when a request or daily cost budget is exhausted."""

    def __init__(self, scope: str, spent: float, limit: float):
        self.scope = scope  # "request" | "day"
        self.spent = spent
        self.limit = limit
        super().__init__(f"{scope} budget exceeded: ${spent:.4f} >= ${limit:.2f}")


class ExecutionTimeout(Exception):
    """Raised when an execution exceeds ``execution_timeout_seconds``."""


# ── Event emitter ─────────────────────────────────────────────────────────────

_sink = logging.getLogger("clinicaliq.telemetry")
if not _sink.handlers:
    _handler = logging.StreamHandler(sys.stdout)
    _handler.setFormatter(logging.Formatter("%(message)s"))
    _sink.addHandler(_handler)
    _sink.setLevel(logging.INFO)
    _sink.propagate = False

    def _add_file_sink() -> None:
        """Also append events to a local JSONL file so metrics can be computed any time.

        Skipped on Lambda (read-only filesystem; stdout already goes to CloudWatch).
        Any failure here is ignored: telemetry must never stop the app from starting.
        """
        try:
            import os
            from logging.handlers import RotatingFileHandler
            from pathlib import Path

            if os.environ.get("AWS_LAMBDA_FUNCTION_NAME"):
                return
            configured = get_settings().telemetry_log_file.strip()
            if not configured:
                return
            path = Path(configured)
            if not path.is_absolute():
                path = Path(__file__).resolve().parents[2] / path  # backend/<path>
            path.parent.mkdir(parents=True, exist_ok=True)
            fh = RotatingFileHandler(path, maxBytes=10_000_000, backupCount=5, encoding="utf-8")
            fh.setFormatter(logging.Formatter("%(message)s"))
            _sink.addHandler(fh)
        except Exception:
            pass

    _add_file_sink()


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def emit(event_type: str, operation_id: str, **fields: Any) -> None:
    """Write one telemetry event. Never raises."""
    try:
        s = get_settings()
        if not s.telemetry_enabled:
            return
        ctx = _ctx_var.get()
        node = _node_var.get()
        event: dict[str, Any] = {
            "schema_version": SCHEMA_VERSION,
            "event_id": f"{operation_id}:{event_type}",
            "event_type": event_type,
            "timestamp": _now_iso(),
            "environment": s.app_env,
            "agent_name": AGENT_NAME,
            "graph_version": GRAPH_VERSION,
        }
        if ctx is not None:
            event.update(
                task_id=ctx.task_id,
                thread_id=ctx.thread_id,
                execution_id=ctx.execution_id,
                trace_id=ctx.trace_id,
            )
        if node is not None and "node_name" not in fields:
            event.update(node_name=node.name, node_attempt_id=node.attempt_id)
        event.update({k: v for k, v in fields.items() if v is not None})
        _sink.info(json.dumps(event, default=str, separators=(",", ":")))
    except Exception:  # telemetry must never break the agent
        pass


# ── Execution context ─────────────────────────────────────────────────────────

@dataclass
class NodeInfo:
    name: str
    attempt_id: str


@dataclass
class ExecutionContext:
    task_id: str
    thread_id: str
    execution_id: str
    trace_id: str
    started: float = field(default_factory=time.perf_counter)
    input_tokens: int = 0
    output_tokens: int = 0
    cost_usd: float = 0.0
    model_calls: int = 0
    model_call_retries: int = 0
    usage_unknown_calls: int = 0
    unpriced_calls: int = 0
    tool_calls: int = 0
    node_attempts: int = 0
    node_retries: int = 0
    degraded_components: set = field(default_factory=set)
    budget_exceeded: Optional[BudgetExceeded] = None
    attributes: dict = field(default_factory=dict)  # extra fields for the terminal event
    _attempt_counts: dict = field(default_factory=dict)
    _lock: threading.Lock = field(default_factory=threading.Lock)


_ctx_var: contextvars.ContextVar[Optional[ExecutionContext]] = contextvars.ContextVar(
    "clinicaliq_execution", default=None
)
_node_var: contextvars.ContextVar[Optional[NodeInfo]] = contextvars.ContextVar(
    "clinicaliq_node", default=None
)


def current() -> Optional[ExecutionContext]:
    return _ctx_var.get()


def mark_degraded(component: str) -> None:
    """Record that a component fell back to a degraded result (execution still completes)."""
    ctx = current()
    if ctx is not None:
        with ctx._lock:
            ctx.degraded_components.add(component)


# ── Cost and budgets ──────────────────────────────────────────────────────────

_BEDROCK_PROFILE_RE = re.compile(r"^(?:(?:us|eu|apac|global|us-gov)\.)?(?:anthropic\.)?")
_BEDROCK_SUFFIX_RE = re.compile(r"-v\d+(?::\d+)?$")


def _normalize_model_id(model: str) -> str:
    """Strip Bedrock region-profile / provider prefix and version suffix."""
    return _BEDROCK_SUFFIX_RE.sub("", _BEDROCK_PROFILE_RE.sub("", model or ""))


def estimate_cost(model: str, input_tokens: int, output_tokens: int) -> tuple[float, bool]:
    """Return (cost_usd, price_known). Unpriced models use a conservative fallback."""
    prices = PRICE_PER_1K.get(model) or PRICE_PER_1K.get(_normalize_model_id(model))
    known = prices is not None
    p_in, p_out = prices or FALLBACK_PRICE_PER_1K
    return round(input_tokens / 1000 * p_in + output_tokens / 1000 * p_out, 6), known


class _DailySpend:
    """In-process UTC-day spend counter. Per container on Lambda; see docs/TELEMETRY.md."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._day = ""
        self._spent = 0.0

    def _roll(self) -> None:
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        if today != self._day:
            self._day, self._spent = today, 0.0

    def add(self, amount: float) -> float:
        with self._lock:
            self._roll()
            self._spent += amount
            return self._spent

    def spent(self) -> float:
        with self._lock:
            self._roll()
            return self._spent

    def reset(self) -> None:
        with self._lock:
            self._day, self._spent = "", 0.0


daily_spend = _DailySpend()


def check_budget() -> None:
    """Raise BudgetExceeded if the next model call would start over budget."""
    ctx = current()
    s = get_settings()
    day_spent = daily_spend.spent()
    exceeded: Optional[BudgetExceeded] = None
    if day_spent >= s.max_cost_per_day_usd:
        exceeded = BudgetExceeded("day", day_spent, s.max_cost_per_day_usd)
    elif ctx is not None and ctx.cost_usd >= s.max_cost_per_request_usd:
        exceeded = BudgetExceeded("request", ctx.cost_usd, s.max_cost_per_request_usd)
    if exceeded is None:
        return
    if ctx is not None:
        first = False
        with ctx._lock:
            if ctx.budget_exceeded is None:
                ctx.budget_exceeded = exceeded
                first = True
        if first:
            emit(
                "budget.exceeded", f"{ctx.execution_id}:budget",
                budget_scope=exceeded.scope,
                spent_usd=round(exceeded.spent, 6),
                limit_usd=exceeded.limit,
            )
    raise exceeded


# ── Spans ─────────────────────────────────────────────────────────────────────

def _ms(start: float) -> float:
    return round((time.perf_counter() - start) * 1000, 1)


@asynccontextmanager
async def execution(
    trace_id: str,
    thread_id: Optional[str] = None,
    task_id: Optional[str] = None,
):
    """Open an execution: emits started and exactly one terminal event."""
    ctx = ExecutionContext(
        task_id=task_id or str(uuid.uuid4()),
        thread_id=thread_id or str(uuid.uuid4()),
        execution_id=str(uuid.uuid4()),
        trace_id=trace_id,
    )
    token = _ctx_var.set(ctx)
    emit("execution.started", ctx.execution_id)
    status, category, error = "success", None, None
    try:
        yield ctx
    except BaseException as exc:
        error = f"{type(exc).__name__}: {str(exc)[:200]}"
        if isinstance(exc, ExecutionTimeout):
            status, category = "timeout", "timeout"
        elif isinstance(exc, BudgetExceeded):
            status, category = "budget_exceeded", f"budget_{exc.scope}"
        elif isinstance(exc, asyncio.CancelledError):
            status, category = "cancelled", "cancelled"
        else:
            status, category = "failed", type(exc).__name__
        raise
    finally:
        duration = _ms(ctx.started)
        event_type = (
            "execution.completed" if status == "success"
            else "execution.cancelled" if status == "cancelled"
            else "execution.failed"
        )
        emit(
            event_type, ctx.execution_id,
            status=status,
            failure_category=category,
            error=error,
            duration_ms=duration,
            active_duration_ms=duration,  # no human-wait pauses until HITL interrupts exist
            input_tokens=ctx.input_tokens,
            output_tokens=ctx.output_tokens,
            estimated_cost_usd=round(ctx.cost_usd, 6),
            price_table_version=PRICE_TABLE_VERSION,
            model_calls=ctx.model_calls,
            model_call_retries=ctx.model_call_retries,
            usage_unknown_calls=ctx.usage_unknown_calls,
            unpriced_calls=ctx.unpriced_calls,
            tool_calls=ctx.tool_calls,
            node_attempts=ctx.node_attempts,
            node_retries=ctx.node_retries,
            degraded=bool(ctx.degraded_components),
            degraded_components=sorted(ctx.degraded_components) or None,
            **ctx.attributes,
        )
        _ctx_var.reset(token)


@asynccontextmanager
async def node_attempt(node_name: str):
    """Span one attempt of a graph node (or a child agent inside a node)."""
    ctx = current()
    if ctx is None:
        yield None
        return
    with ctx._lock:
        n = ctx._attempt_counts.get(node_name, 0) + 1
        ctx._attempt_counts[node_name] = n
        ctx.node_attempts += 1
        if n > 1:
            ctx.node_retries += 1
    parent = _node_var.get()
    info = NodeInfo(node_name, str(uuid.uuid4()))
    token = _node_var.set(info)
    extra = {"attempt_number": n, "parent_attempt_id": parent.attempt_id if parent else None}
    emit("node.attempt.started", info.attempt_id, node_name=node_name, **extra)
    t0 = time.perf_counter()
    try:
        yield info
    except BaseException as exc:
        cancelled = isinstance(exc, asyncio.CancelledError)
        emit(
            "node.attempt.failed", info.attempt_id, node_name=node_name,
            status="cancelled" if cancelled else "failed",
            error_type=type(exc).__name__, duration_ms=_ms(t0), **extra,
        )
        raise
    else:
        emit(
            "node.attempt.completed", info.attempt_id, node_name=node_name,
            status="success", duration_ms=_ms(t0), **extra,
        )
    finally:
        _node_var.reset(token)


def traced_node(name: str):
    """Decorator for async LangGraph node functions."""
    def decorator(fn):
        @functools.wraps(fn)
        async def wrapper(*args, **kwargs):
            async with node_attempt(name):
                return await fn(*args, **kwargs)
        return wrapper
    return decorator


class ModelCall:
    """Handle yielded by :func:`model_call`; call ``record`` with the LLM response."""

    def __init__(self, call_id: str, agent: str, model: str):
        self.call_id, self.agent, self.model = call_id, agent, model
        self.usage_known = False
        self.input_tokens = 0
        self.output_tokens = 0
        self.cost_usd: Optional[float] = None
        self.price_known = False

    def record(self, result: Any) -> None:
        usage = getattr(result, "usage_metadata", None) or {}
        in_t = usage.get("input_tokens") or usage.get("prompt_tokens")
        out_t = usage.get("output_tokens") or usage.get("completion_tokens")
        meta = getattr(result, "response_metadata", None) or {}
        reported = meta.get("model_name") or meta.get("model")
        if reported:
            self.model = reported
        if in_t is None and out_t is None:
            return  # usage unknown: leave counters untouched and flag it
        self.usage_known = True
        self.input_tokens, self.output_tokens = int(in_t or 0), int(out_t or 0)
        self.cost_usd, self.price_known = estimate_cost(
            self.model, self.input_tokens, self.output_tokens
        )


@contextmanager
def model_call(agent: str, model: str, attempt: int = 0):
    """Span one provider call. Budget is checked first; usage is added on success."""
    check_budget()
    ctx = current()
    mc = ModelCall(str(uuid.uuid4()), agent, model)
    if ctx is not None:
        with ctx._lock:
            ctx.model_calls += 1
            if attempt > 0:
                ctx.model_call_retries += 1
    t0 = time.perf_counter()
    try:
        yield mc
    except BaseException as exc:
        emit(
            "model_call.failed", mc.call_id, purpose=agent, model=mc.model,
            attempt=attempt, status="failed",
            error_type=type(exc).__name__, duration_ms=_ms(t0),
        )
        raise
    else:
        if ctx is not None:
            with ctx._lock:
                if mc.usage_known:
                    ctx.input_tokens += mc.input_tokens
                    ctx.output_tokens += mc.output_tokens
                    ctx.cost_usd += mc.cost_usd or 0.0
                    if not mc.price_known:
                        ctx.unpriced_calls += 1
                else:
                    ctx.usage_unknown_calls += 1
        if mc.usage_known and mc.cost_usd:
            daily_spend.add(mc.cost_usd)
        emit(
            "model_call.completed", mc.call_id, purpose=agent, model=mc.model,
            attempt=attempt, status="success", duration_ms=_ms(t0),
            usage_known=mc.usage_known,
            input_tokens=mc.input_tokens if mc.usage_known else None,
            output_tokens=mc.output_tokens if mc.usage_known else None,
            estimated_cost_usd=mc.cost_usd if mc.usage_known else None,
            price_known=mc.price_known if mc.usage_known else None,
            price_table_version=PRICE_TABLE_VERSION,
        )


@contextmanager
def tool_call(tool_name: str, **attributes: Any):
    """Span one non-LLM tool call (e.g. a ChromaDB search). Yields a dict for result fields."""
    ctx = current()
    call_id = str(uuid.uuid4())
    if ctx is not None:
        with ctx._lock:
            ctx.tool_calls += 1
    result_fields: dict[str, Any] = {}
    t0 = time.perf_counter()
    try:
        yield result_fields
    except BaseException as exc:
        emit(
            "tool_call.failed", call_id, tool_name=tool_name, status="failed",
            error_type=type(exc).__name__, duration_ms=_ms(t0), attributes=attributes or None,
        )
        raise
    else:
        emit(
            "tool_call.completed", call_id, tool_name=tool_name, status="success",
            duration_ms=_ms(t0), attributes={**attributes, **result_fields} or None,
        )
