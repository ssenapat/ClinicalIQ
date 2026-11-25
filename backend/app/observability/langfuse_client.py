"""Langfuse observability (SDK v5 / OpenTelemetry based).

Design:
- One root span per clinical request (`traced_request`), carrying session_id,
  user_id, tags and environment so traces are filterable in the Langfuse UI.
- Each agent's LangChain callback handler is attached to that trace through an
  explicit `trace_context`, so spans nest correctly even when LangGraph runs
  nodes in parallel tasks.
- PHI is masked client-side before anything leaves the process.
- Everything is a no-op when keys are not configured, and never raises into
  the request path.

The app's `trace_id` (a dashed UUID) maps to the Langfuse trace id by removing
the dashes, i.e. `trace_id.replace("-", "")` (32 hex chars).
"""
import asyncio
import re
from contextlib import contextmanager
from functools import lru_cache
from typing import Any, Iterator, Optional

from app.config import get_settings

_PHI_PATTERNS = [
    (re.compile(r"\bPT-\d+\b", re.I), "[PATIENT_ID]"),
    (re.compile(r"\b\d{3}-\d{2}-\d{4}\b"), "[SSN]"),
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"), "[EMAIL]"),
    (re.compile(r"\b(?:\+?\d{1,2}[ .-]?)?\(?\d{3}\)?[ .-]\d{3}[ .-]\d{4}\b"), "[PHONE]"),
]


def _mask(*, data: Any, **_: Any) -> Any:
    """Recursively redact identifiers from inputs/outputs/metadata."""
    if isinstance(data, str):
        for pattern, repl in _PHI_PATTERNS:
            data = pattern.sub(repl, data)
        return data
    if isinstance(data, dict):
        return {k: _mask(data=v) for k, v in data.items()}
    if isinstance(data, (list, tuple)):
        return [_mask(data=v) for v in data]
    return data


def _lf_trace_id(trace_id: str) -> str:
    return trace_id.replace("-", "")


@lru_cache(maxsize=1)
def _get_langfuse():
    s = get_settings()
    if not s.langfuse_secret_key or not s.langfuse_public_key:
        return None
    try:
        from langfuse import Langfuse
        return Langfuse(
            secret_key=s.langfuse_secret_key,
            public_key=s.langfuse_public_key,
            base_url=s.langfuse_base_url,
            environment=s.app_env,
            mask=_mask,
        )
    except Exception:
        return None


@contextmanager
def traced_request(
    trace_id: str,
    name: str,
    user_role: str = "",
    session_id: Optional[str] = None,
    query: str = "",
) -> Iterator[Any]:
    """Root span for one clinical request. Yields the span (or None if disabled)."""
    lf = _get_langfuse()
    if lf is None:
        yield None
        return
    try:
        from langfuse import propagate_attributes
        span_cm = lf.start_as_current_observation(
            name=name,
            as_type="span",
            trace_context={"trace_id": _lf_trace_id(trace_id)},
            input={"query": query[:500]},
        )
        attrs_cm = propagate_attributes(
            user_id=user_role or None,
            session_id=session_id,
            trace_name=name,
            tags=["clinicaliq", s_env()],
            metadata={"app_trace_id": trace_id},
        )
    except Exception:
        yield None
        return
    with span_cm as span, attrs_cm:
        yield span


def s_env() -> str:
    return get_settings().app_env


def get_langfuse_handler(trace_id: str = "", user_role: str = ""):
    """LangChain callback handler whose spans nest under the request's trace."""
    if _get_langfuse() is None:
        return None
    try:
        from langfuse.langchain import CallbackHandler
        ctx = {"trace_id": _lf_trace_id(trace_id)} if trace_id else None
        return CallbackHandler(trace_context=ctx)
    except Exception:
        return None


def log_clinical_event(
    trace_id: str,
    event_type: str,
    user_role: str,
    query: str,
    metadata: Optional[dict] = None,
) -> None:
    """Record a compliance audit event on the request's trace."""
    lf = _get_langfuse()
    if lf is None:
        return
    try:
        lf.create_event(
            trace_context={"trace_id": _lf_trace_id(trace_id)},
            name=f"clinical_{event_type}",
            input={"query_preview": query[:100]},
            metadata={
                "event_type": event_type,
                "role": user_role,
                **(metadata or {}),
            },
        )
        # no per-call flush: batched, flushed once per request by flush_langfuse()
    except Exception:
        pass


def log_quality_score(
    trace_id: str,
    score_name: str,
    value: float,
    comment: str = "",
) -> None:
    """Attach a numeric quality score to the request's trace."""
    lf = _get_langfuse()
    if lf is None:
        return
    try:
        lf.create_score(
            trace_id=_lf_trace_id(trace_id),
            name=score_name,
            value=value,
            data_type="NUMERIC",
            comment=comment or None,
        )
    except Exception:
        pass


def log_agent_cost(
    trace_id: str,
    agent_name: str,
    model: str,
    input_tokens: int,
    output_tokens: int,
    cost_usd: float,
) -> None:
    """Log per-agent token usage as a score for cost attribution."""
    lf = _get_langfuse()
    if lf is None:
        return
    try:
        lf.create_score(
            trace_id=_lf_trace_id(trace_id),
            name=f"cost_usd_{agent_name}",
            value=cost_usd,
            data_type="NUMERIC",
            comment=f"model={model} in={input_tokens} out={output_tokens}",
        )
    except Exception:
        pass


def _flush_sync() -> None:
    lf = _get_langfuse()
    if lf is not None:
        lf.flush()


async def flush_langfuse(timeout: float = 2.0) -> None:
    """Flush buffered events once per request, off the event loop.

    Needed on Lambda, where the container can freeze before the background
    sender runs. Bounded by `timeout` and never raises.
    """
    try:
        await asyncio.wait_for(asyncio.to_thread(_flush_sync), timeout=timeout)
    except Exception:
        pass
