from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class UserRole(str, Enum):
    patient = "patient"
    clinician = "clinician"
    radiologist = "radiologist"
    coordinator = "coordinator"


class QueryType(str, Enum):
    lab = "lab"
    radiology = "radiology"
    allergy = "allergy"
    general = "general"
    mixed = "mixed"


class ClinicalQueryRequest(BaseModel):
    query: str = Field(..., min_length=5, max_length=2000)
    patient_id: str = Field(..., description="Patient ID — required for all queries")
    thread_id: Optional[str] = Field(None, max_length=64, description="Optional conversation ID for grouping executions")


class ExtractedEntity(BaseModel):
    text: str
    entity_type: str  # e.g. "drug", "condition", "lab_test", "allergy", "procedure"
    source_span: Optional[str] = None


class AgentCost(BaseModel):
    model: str
    input_tokens: int = 0
    output_tokens: int = 0
    total_tokens: int = 0
    cost_usd: float = 0.0
    usage_known: Optional[bool] = None
    price_known: Optional[bool] = None


class LabAnalysis(BaseModel):
    summary: str
    abnormal_values: list[dict] = []
    clinical_significance: str
    recommendations: list[str] = []
    reference_ranges_checked: bool = True
    confidence: float = Field(default=0.8, ge=0.0, le=1.0)


class RadiologyAnalysis(BaseModel):
    findings: str
    impression: str
    differential_diagnoses: list[str] = []
    follow_up_recommendations: list[str] = []
    confidence: float = Field(default=0.8, ge=0.0, le=1.0)


class AllergyAnalysis(BaseModel):
    allergies_detected: list[str] = []
    severity_levels: dict[str, str] = {}
    cross_reactivities: list[str] = []
    contraindicated_drugs: list[str] = []
    safe_alternatives: list[str] = []
    emergency_protocol: Optional[str] = None
    confidence: float = Field(default=0.8, ge=0.0, le=1.0)


class SafetyAlert(BaseModel):
    level: str  # "critical", "warning", "info"
    message: str
    action_required: Optional[str] = None


class ClinicalQueryResponse(BaseModel):
    response: str
    query_type: QueryType
    role: UserRole
    patient_id: str
    lab_analysis: Optional[LabAnalysis] = None
    radiology_analysis: Optional[RadiologyAnalysis] = None
    allergy_analysis: Optional[AllergyAnalysis] = None
    safety_alerts: list[SafetyAlert] = []
    sources_used: list[str] = []
    trace_id: Optional[str] = None
    # Agentic intelligence fields
    overall_confidence: float = Field(default=1.0, ge=0.0, le=1.0, description="Weighted mean confidence across agents")
    requires_human_review: bool = Field(default=False, description="True when safety is critical or confidence is low")
    extracted_entities: list[ExtractedEntity] = Field(default_factory=list, description="Medical entities extracted from context")
    agent_costs: dict[str, AgentCost] = Field(default_factory=dict, description="Per-agent token usage and cost attribution")


class PatientInfo(BaseModel):
    patient_id: str
    patient_name: str
    dob: str
    mrn: str


class HealthResponse(BaseModel):
    status: str
    version: str = "2.0.0"
    model: str
    provider: str
