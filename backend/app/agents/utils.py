"""Shared utilities for ClinicalIQ agent nodes."""
from __future__ import annotations
import json
import asyncio
import structlog
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage
from app.observability.telemetry import (
    BudgetExceeded, estimate_cost, mark_degraded, model_call,
)

logger = structlog.get_logger()


# ── Model Tiering ─────────────────────────────────────────────────────────────

def get_routing_llm() -> BaseChatModel:
    """Returns a fast LLM for routing and NER. Falls back to ai_model if ai_routing_model is unset."""
    from app.config import get_settings
    s = get_settings()
    # Use ai_routing_model when explicitly configured, otherwise reuse the main model
    routing_model = s.ai_routing_model or s.ai_model
    if s.ai_provider == "anthropic":
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(
            model=routing_model,
            api_key=s.anthropic_api_key,
            max_tokens=256,
            temperature=0.0,
        )
    elif s.ai_provider == "openai":
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model=routing_model,
            api_key=s.openai_api_key,
            max_tokens=256,
            temperature=0.0,
        )
    elif s.ai_provider == "bedrock":
        from langchain_aws import ChatBedrockConverse
        return ChatBedrockConverse(
            model=routing_model,
            region_name=s.aws_region,
            max_tokens=256,
            temperature=0.0,
        )
    raise ValueError(f"Unsupported AI_PROVIDER: {s.ai_provider}")


def get_analysis_llm() -> BaseChatModel:
    """Returns the configured LLM for deep clinical analysis tasks."""
    from app.agents.orchestrator import get_llm
    return get_llm()


# ── JSON Parsing ──────────────────────────────────────────────────────────────

def parse_json_response(content: str, fallback: dict) -> dict:
    """Extracts JSON from an LLM response, stripping markdown fences if present."""
    try:
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        return json.loads(content)
    except Exception:
        logger.warning("json_parse_failed", extra={"preview": content[:200]})
        return fallback


# ── Token / Cost Extraction ───────────────────────────────────────────────────

def extract_usage(result: AIMessage, model: str) -> dict:
    """Extracts token counts and estimates USD cost from an LLM response.

    Prices come from the versioned table in ``observability.telemetry``. When the
    provider reports no usage, ``usage_known`` is False: counts stay 0 only so
    existing consumers keep working; do not read them as real zeros.
    """
    usage = getattr(result, "usage_metadata", None) or {}
    in_t = usage.get("input_tokens") or usage.get("prompt_tokens")
    out_t = usage.get("output_tokens") or usage.get("completion_tokens")
    usage_known = in_t is not None or out_t is not None
    input_tokens, output_tokens = int(in_t or 0), int(out_t or 0)
    cost_usd, price_known = estimate_cost(model, input_tokens, output_tokens)

    return {
        "model": model,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": input_tokens + output_tokens,
        "cost_usd": cost_usd,
        "usage_known": usage_known,
        "price_known": price_known,
    }


def _default_model() -> str:
    from app.config import get_settings
    return get_settings().ai_model


# ── Retry with Closed-Loop Recovery ──────────────────────────────────────────

async def invoke_with_retry(
    chain,
    inputs: dict,
    agent_name: str,
    max_retries: int = 2,
    base_delay: float = 1.0,
    callbacks: list | None = None,
) -> AIMessage:
    """
    Closed-loop retry using ainvoke (non-blocking): detect → diagnose → back off → retry.
    Uses exponential backoff; logs diagnostic context on each failure.
    """
    # run_name makes the Langfuse span read "router"/"allergy_safety" etc.
    cfg = {"callbacks": callbacks, "run_name": agent_name} if callbacks else {}
    last_exc: Exception | None = None

    for attempt in range(max_retries + 1):
        try:
            # ainvoke is the async variant — does not block the event loop
            with model_call(agent_name, _default_model(), attempt) as mc:
                result = await chain.ainvoke(inputs, config=cfg)
                mc.record(result)
            if attempt > 0:
                logger.info("agent_retry_succeeded", agent=agent_name, attempt=attempt)
            return result
        except BudgetExceeded:
            raise  # never retry once a budget is exhausted
        except Exception as exc:
            last_exc = exc
            exc_type = type(exc).__name__
            logger.warning(
                "agent_invocation_failed",
                agent=agent_name,
                attempt=attempt,
                error_type=exc_type,
                error=str(exc)[:200],
            )
            if attempt < max_retries:
                delay = base_delay * (2 ** attempt)
                logger.info("agent_backing_off", agent=agent_name, delay_seconds=delay)
                await asyncio.sleep(delay)

    logger.error("agent_all_retries_exhausted", agent=agent_name, error=str(last_exc))
    mark_degraded(agent_name)
    raise last_exc


# ── Relevance Filtering ───────────────────────────────────────────────────────

def filter_by_relevance(docs: list[dict], threshold: float = 0.30) -> list[dict]:
    """Removes retrieved docs whose cosine similarity score is below threshold."""
    filtered = [d for d in docs if d.get("score", 1.0) >= threshold]
    if not filtered and docs:
        # Always return at least the best result to avoid empty context
        return [max(docs, key=lambda d: d.get("score", 0))]
    return filtered
