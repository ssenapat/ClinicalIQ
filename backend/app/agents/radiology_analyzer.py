"""Radiology Analyzer Agent - interprets text-based radiology reports."""
import asyncio
from langchain_core.prompts import ChatPromptTemplate
from app.agents.state import ClinicalState
from app.agents.utils import parse_json_response, extract_usage, invoke_with_retry
from app.observability.langfuse_client import get_langfuse_handler
from app.config import get_settings

RADIOLOGY_SYSTEM_PROMPT = """You are an expert radiologist assistant. Analyze radiology report text.

For each report:
1. Summarize key findings clearly
2. State the impression/diagnosis
3. List differential diagnoses in order of likelihood
4. Provide follow-up recommendations
5. Rate your confidence based on the quality and completeness of the retrieved imaging context

Respond in valid JSON with this exact structure:
{{
  "findings": "Key imaging findings described",
  "impression": "Primary radiological diagnosis/impression",
  "differential_diagnoses": ["most likely", "second possibility", "third possibility"],
  "follow_up_recommendations": ["recommendation 1", "recommendation 2"],
  "confidence": 0.85
}}

Set confidence between 0.0 and 1.0:
- 0.9-1.0: complete radiology report with clear findings retrieved
- 0.7-0.9: partial report, key findings present
- 0.5-0.7: indirect context only
- below 0.5: no imaging context, inference from clinical history only"""

RADIOLOGY_HUMAN_TEMPLATE = """Role: {role}
Query: {query}

Radiology Report Context:
{context}

Provide imaging analysis appropriate for a {role}."""

_PROMPT = ChatPromptTemplate.from_messages([
    ("system", RADIOLOGY_SYSTEM_PROMPT),
    ("human", RADIOLOGY_HUMAN_TEMPLATE),
])

_FALLBACK = {
    "findings": "Radiology analysis unavailable due to a processing error.",
    "impression": "Please retry or consult the original imaging report.",
    "differential_diagnoses": [],
    "follow_up_recommendations": [],
    "confidence": 0.0,
}


async def radiology_analyzer_node(state: ClinicalState) -> dict:
    """LangGraph node: analyzes radiology reports with confidence scoring and cost tracking."""
    from app.agents.orchestrator import get_llm
    s = get_settings()
    llm = get_llm()
    chain = _PROMPT | llm

    callbacks = []
    handler = get_langfuse_handler(trace_id=state.get("trace_id", ""))
    if handler:
        callbacks.append(handler)

    context = "\n\n---\n\n".join(state.get("retrieved_context", [])[:3])

    try:
        result = await invoke_with_retry(
            chain,
            {"role": state["user_role"], "query": state["query"], "context": context or "No specific radiology context retrieved."},
            agent_name="radiology_analyzer",
            callbacks=callbacks,
        )
        radiology_data = parse_json_response(result.content, _FALLBACK)
        usage = extract_usage(result, s.ai_model)
    except Exception:
        radiology_data = _FALLBACK
        usage = {"model": s.ai_model, "input_tokens": 0, "output_tokens": 0, "total_tokens": 0, "cost_usd": 0.0}

    confidence = float(radiology_data.get("confidence", 0.8))

    costs = {**state.get("agent_costs", {}), "radiology": usage}
    scores = {**state.get("confidence_scores", {}), "radiology": confidence}

    return {
        "radiology_analysis": radiology_data,
        "agent_costs": costs,
        "confidence_scores": scores,
    }
