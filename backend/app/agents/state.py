from typing import Optional
from typing_extensions import TypedDict
from app.models.schemas import QueryType, UserRole, LabAnalysis, RadiologyAnalysis, AllergyAnalysis, SafetyAlert


class ClinicalState(TypedDict):
    user_role: str
    query: str
    patient_id: Optional[str]
    query_type: str
    retrieved_context: list[str]
    retrieved_docs: list[dict]           # raw docs with scores for relevance filtering
    lab_analysis: Optional[dict]
    radiology_analysis: Optional[dict]
    allergy_analysis: Optional[dict]
    safety_alerts: list[dict]
    sources_used: list[str]
    response: str
    trace_id: str
    error: Optional[str]
    # Agentic intelligence fields
    confidence_scores: dict              # {"lab": 0.9, "radiology": 0.7, "allergy": 0.85}
    overall_confidence: float
    requires_human_review: bool
    extracted_entities: list[dict]       # medical entities from NER node
    agent_costs: dict                    # {"lab": {model, tokens, cost}, ...}
