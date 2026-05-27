"""Lab Interpreter Agent - analyzes CBC, LFT, KFT, thyroid, cardiac panels."""
import asyncio
from langchain_core.prompts import ChatPromptTemplate
from app.agents.state import ClinicalState
from app.agents.utils import parse_json_response, extract_usage, invoke_with_retry
from app.observability.langfuse_client import get_langfuse_handler
from app.config import get_settings

LAB_SYSTEM_PROMPT = """You are an expert clinical laboratory interpreter. Analyze lab results with precision.

For each lab result:
1. Identify abnormal values (high/low) with their reference ranges
2. Explain the clinical significance of abnormalities
3. Suggest the most likely clinical diagnosis
4. Recommend appropriate follow-up tests and management
5. Rate your confidence based on how much supporting clinical context was available

Respond in valid JSON with this exact structure:
{{
  "summary": "Brief overview of the lab findings",
  "abnormal_values": [{{"test": "name", "value": "result", "reference": "range", "direction": "HIGH/LOW", "significance": "meaning"}}],
  "clinical_significance": "What these results mean clinically",
  "recommendations": ["recommendation 1", "recommendation 2"],
  "confidence": 0.85
}}

Set confidence between 0.0 and 1.0:
- 0.9-1.0: rich, directly relevant lab context retrieved
- 0.7-0.9: partial context, reasonable inference possible
- 0.5-0.7: minimal context, interpretation is general
- below 0.5: no supporting context, high uncertainty"""

LAB_HUMAN_TEMPLATE = """Role: {role}
Query: {query}

Relevant Clinical Context:
{context}

Provide lab interpretation appropriate for a {role}."""

_PROMPT = ChatPromptTemplate.from_messages([
    ("system", LAB_SYSTEM_PROMPT),
    ("human", LAB_HUMAN_TEMPLATE),
])

_FALLBACK = {
    "summary": "Lab analysis unavailable due to a processing error.",
    "abnormal_values": [],
    "clinical_significance": "Please retry or consult the original lab report.",
    "recommendations": [],
    "confidence": 0.0,
}


async def lab_interpreter_node(state: ClinicalState) -> dict:
    """LangGraph node: interprets lab results with confidence scoring and cost tracking."""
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
            {"role": state["user_role"], "query": state["query"], "context": context or "No specific lab context retrieved."},
            agent_name="lab_interpreter",
            callbacks=callbacks,
        )
        lab_data = parse_json_response(result.content, _FALLBACK)
        usage = extract_usage(result, s.ai_model)
    except Exception:
        lab_data = _FALLBACK
        usage = {"model": s.ai_model, "input_tokens": 0, "output_tokens": 0, "total_tokens": 0, "cost_usd": 0.0}

    confidence = float(lab_data.get("confidence", 0.8))

    costs = {**state.get("agent_costs", {}), "lab": usage}
    scores = {**state.get("confidence_scores", {}), "lab": confidence}

    return {
        "lab_analysis": lab_data,
        "agent_costs": costs,
        "confidence_scores": scores,
    }
