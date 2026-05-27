"""Shared utilities for ClinicalIQ agent nodes."""
from __future__ import annotations
import json
import asyncio
import structlog
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage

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

_COST_PER_1K = {
    # Anthropic models (input, output) per 1K tokens in USD
    "claude-haiku-4-5-20251001": (0.00025, 0.00125),
    "claude-haiku-3-5": (0.00025, 0.00125),
    "claude-sonnet-4-5": (0.003, 0.015),
    "claude-sonnet-4-6": (0.003, 0.015),
    "claude-opus-4-5": (0.015, 0.075),
    # OpenAI models
    "gpt-4o-mini": (0.00015, 0.0006),
    "gpt-4o": (0.005, 0.015),
}


def extract_usage(result: AIMessage, model: str) -> dict:
    """Extracts token counts and estimates USD cost from an LLM response."""
    usage = getattr(result, "usage_metadata", None) or {}
    input_tokens = usage.get("input_tokens", 0) or usage.get("prompt_tokens", 0)
    output_tokens = usage.get("output_tokens", 0) or usage.get("completion_tokens", 0)

    costs = _COST_PER_1K.get(model, (0.001, 0.003))
    cost_usd = (input_tokens / 1000 * costs[0]) + (output_tokens / 1000 * costs[1])

    return {
        "model": model,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": input_tokens + output_tokens,
        "cost_usd": round(cost_usd, 6),
    }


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
    cfg = {"callbacks": callbacks} if callbacks else {}
    last_exc: Exception | None = None

    for attempt in range(max_retries + 1):
        try:
            # ainvoke is the async variant — does not block the event loop
            result = await chain.ainvoke(inputs, config=cfg)
            if attempt > 0:
                logger.info("agent_retry_succeeded", agent=agent_name, attempt=attempt)
            return result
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
    raise last_exc


# ── Relevance Filtering ───────────────────────────────────────────────────────

def filter_by_relevance(docs: list[dict], threshold: float = 0.30) -> list[dict]:
    """Removes retrieved docs whose cosine similarity score is below threshold."""
    filtered = [d for d in docs if d.get("score", 1.0) >= threshold]
    if not filtered and docs:
        # Always return at least the best result to avoid empty context
        return [max(docs, key=lambda d: d.get("score", 0))]
    return filtered
