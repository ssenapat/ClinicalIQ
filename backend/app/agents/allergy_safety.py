"""Allergy Safety Agent - checks allergies, cross-reactivities, drug interactions."""
import asyncio
import json
from langchain_core.prompts import ChatPromptTemplate
from app.agents.state import ClinicalState
from app.agents.utils import parse_json_response, extract_usage, invoke_with_retry
from app.observability.langfuse_client import get_langfuse_handler
from app.knowledge_graph.medical_ontology import get_cross_reactivities, get_contraindications
from app.config import get_settings

ALLERGY_SYSTEM_PROMPT = """You are a clinical pharmacist and allergy safety specialist.

Analyze the query for allergy and drug safety concerns:
1. Identify any allergies mentioned or implied
2. Check severity levels (mild/moderate/severe/anaphylaxis)
3. Identify cross-reactivities with related substances
4. List contraindicated medications
5. Suggest safe alternatives
6. Provide emergency protocol if severe allergy detected
7. Rate your confidence based on allergy record completeness in the retrieved context

CRITICAL: Flag any anaphylaxis risk prominently.

Respond in valid JSON:
{{
  "allergies_detected": ["allergen1", "allergen2"],
  "severity_levels": {{"allergen1": "severe", "allergen2": "moderate"}},
  "cross_reactivities": ["related substance 1", "related substance 2"],
  "contraindicated_drugs": ["drug1", "drug2"],
  "safe_alternatives": ["alternative1", "alternative2"],
  "emergency_protocol": "Epinephrine 0.3mg IM if anaphylaxis occurs" or null,
  "confidence": 0.85
}}

Set confidence between 0.0 and 1.0:
- 0.9-1.0: explicit allergy records retrieved with full details
- 0.7-0.9: partial allergy history available
- 0.5-0.7: inferred from query only, no allergy records
- below 0.5: no allergy context available"""

ALLERGY_HUMAN_TEMPLATE = """Role: {role}
Query: {query}

Allergy Context from Records:
{context}

Knowledge Graph Cross-reactivities: {cross_reactivities}
Knowledge Graph Contraindications: {contraindications}

Assess allergy safety for a {role}."""

_PROMPT = ChatPromptTemplate.from_messages([
    ("system", ALLERGY_SYSTEM_PROMPT),
    ("human", ALLERGY_HUMAN_TEMPLATE),
])

_FALLBACK = {
    "allergies_detected": [],
    "severity_levels": {},
    "cross_reactivities": [],
    "contraindicated_drugs": [],
    "safe_alternatives": [],
    "emergency_protocol": None,
    "confidence": 0.0,
}

_COMMON_DRUGS = [
    "ibuprofen", "aspirin", "naproxen", "paracetamol", "acetaminophen",
    "amoxicillin", "penicillin", "sulfa", "bactrim", "trimethoprim",
    "peanut", "wheat", "fish", "milk", "soy", "gluten", "tree nut",
    "latex", "bee", "wasp",
]


def _extract_drug_mentions(query: str) -> list[str]:
    query_lower = query.lower()
    return [drug for drug in _COMMON_DRUGS if drug in query_lower]



def _as_str_list(value) -> list[str]:
    """Coerce an LLM-provided field into a flat list of strings.

    The model sometimes returns a dict (e.g. {drug: [alternatives]}), a single
    string, or null where a list is expected.
    """
    if value is None:
        return []
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        items = []
        for k, v in value.items():
            items.extend(_as_str_list(v) or [str(k)])
        return items
    if isinstance(value, (list, tuple, set)):
        items = []
        for v in value:
            items.extend(_as_str_list(v))
        return items
    return [str(value)]


def _normalize_allergy_data(data: dict) -> dict:
    data = dict(data) if isinstance(data, dict) else dict(_FALLBACK)
    for key in ("contraindicated_drugs", "safe_alternatives", "cross_reactivities"):
        if key in data:
            data[key] = _as_str_list(data[key])
    sev = data.get("severity_levels")
    data["severity_levels"] = (
        {str(k): str(v) for k, v in sev.items()} if isinstance(sev, dict) else {}
    )
    return data

async def allergy_safety_node(state: ClinicalState) -> dict:
    """LangGraph node: checks allergy safety with confidence scoring and HITL triggering."""
    from app.agents.orchestrator import get_llm
    s = get_settings()
    llm = get_llm()
    chain = _PROMPT | llm

    callbacks = []
    handler = get_langfuse_handler(trace_id=state.get("trace_id", ""))
    if handler:
        callbacks.append(handler)

    context = "\n\n---\n\n".join(state.get("retrieved_context", [])[:4])

    mentioned_drugs = _extract_drug_mentions(state["query"])
    cross_reacts = []
    contraindics = []
    for drug in mentioned_drugs:
        cross_reacts.extend(get_cross_reactivities(drug))
        contraindics.extend(get_contraindications(drug))

    try:
        result = await invoke_with_retry(
            chain,
            {
                "role": state["user_role"],
                "query": state["query"],
                "context": context or "No specific allergy records retrieved.",
                "cross_reactivities": json.dumps(cross_reacts) if cross_reacts else "None identified from query.",
                "contraindications": json.dumps(contraindics) if contraindics else "None identified from query.",
            },
            agent_name="allergy_safety",
            callbacks=callbacks,
        )
        allergy_data = _normalize_allergy_data(parse_json_response(result.content, _FALLBACK))
        usage = extract_usage(result, s.ai_model)
    except Exception:
        allergy_data = _FALLBACK
        usage = {"model": s.ai_model, "input_tokens": 0, "output_tokens": 0, "total_tokens": 0, "cost_usd": 0.0}

    confidence = float(allergy_data.get("confidence", 0.8))

    # Build safety alerts
    safety_alerts = list(state.get("safety_alerts", []))
    severity = allergy_data.get("severity_levels", {})
    has_critical = False

    for allergen, level in severity.items():
        if level.lower() in ("severe", "anaphylaxis"):
            has_critical = True
            safety_alerts.append({
                "level": "critical",
                "message": f"SEVERE ALLERGY: {allergen} - Anaphylaxis risk",
                "action_required": "Ensure EpiPen available. Avoid all exposures.",
            })
        elif level.lower() == "moderate":
            safety_alerts.append({
                "level": "warning",
                "message": f"Moderate allergy to {allergen} documented",
                "action_required": "Verify exposure history before prescribing.",
            })

    for drug in allergy_data.get("contraindicated_drugs", []):
        has_critical = True
        safety_alerts.append({
            "level": "critical",
            "message": f"CONTRAINDICATED: {drug} - Do not prescribe",
            "action_required": f"Use safe alternatives: {', '.join(allergy_data.get('safe_alternatives', [])[:2])}",
        })

    # HITL: require human review when critical safety alerts are present or confidence is low
    requires_hitl = has_critical or confidence < 0.5

    costs = {**state.get("agent_costs", {}), "allergy": usage}
    scores = {**state.get("confidence_scores", {}), "allergy": confidence}

    return {
        "allergy_analysis": allergy_data,
        "safety_alerts": safety_alerts,
        "agent_costs": costs,
        "confidence_scores": scores,
        "requires_human_review": requires_hitl,
    }
