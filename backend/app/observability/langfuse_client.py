"""Langfuse observability: audit trails, compliance logging, quality scoring."""
from functools import lru_cache
from typing import Optional
from app.config import get_settings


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
            host=s.langfuse_base_url,
        )
    except Exception:
        return None


def get_langfuse_handler(trace_id: str = "", user_role: str = ""):
    """Returns a LangChain callback handler for span-level Langfuse tracing."""
    s = get_settings()
    if not s.langfuse_secret_key or not s.langfuse_public_key:
        return None
    try:
        from langfuse.callback import CallbackHandler
        return CallbackHandler(
            secret_key=s.langfuse_secret_key,
            public_key=s.langfuse_public_key,
            host=s.langfuse_base_url,
            trace_id=trace_id or None,
            user_id=user_role or None,
            tags=["clinicaliq", "production"],
        )
    except Exception:
        return None


def log_clinical_event(
    trace_id: str,
    event_type: str,
    user_role: str,
    query: str,
    metadata: Optional[dict] = None,
) -> None:
    """Log a clinical event for compliance audit trail."""
    lf = _get_langfuse()
    if lf is None:
        return
    try:
        lf.trace(
            id=trace_id,
            name=f"clinical_{event_type}",
            user_id=user_role,
            metadata={
                "event_type": event_type,
                "role": user_role,
                "query_preview": query[:100],
                **(metadata or {}),
            },
            tags=["clinicaliq", event_type, user_role],
        )
        lf.flush()
    except Exception:
        pass


def log_quality_score(
    trace_id: str,
    score_name: str,
    value: float,
    comment: str = "",
) -> None:
    """
    Records a custom quality score on an existing trace span.
    Used for: overall_confidence, retrieval_relevance, agent_agreement.
    """
    lf = _get_langfuse()
    if lf is None:
        return
    try:
        lf.score(
            trace_id=trace_id,
            name=score_name,
            value=value,
            comment=comment or None,
        )
        lf.flush()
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
    """Logs per-agent token usage as a Langfuse score for cost attribution."""
    lf = _get_langfuse()
    if lf is None:
        return
    try:
        lf.score(
            trace_id=trace_id,
            name=f"cost_usd_{agent_name}",
            value=cost_usd,
            comment=f"model={model} in={input_tokens} out={output_tokens}",
        )
        lf.flush()
    except Exception:
        pass
