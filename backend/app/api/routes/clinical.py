from fastapi import APIRouter, Depends, HTTPException
from app.models.schemas import (
    ClinicalQueryRequest, ClinicalQueryResponse, QueryType,
    SafetyAlert, LabAnalysis, RadiologyAnalysis, AllergyAnalysis,
    UserRole, PatientInfo, AgentCost, ExtractedEntity,
)
from app.agents.orchestrator import run_clinical_query
from app.observability.langfuse_client import log_clinical_event
from app.observability.telemetry import BudgetExceeded, ExecutionTimeout
from app.auth.dependencies import get_current_user, require_patient_access
from app.auth.models import TokenData
from app.auth.users_store import PATIENTS_INFO
import structlog

logger = structlog.get_logger()
router = APIRouter(prefix="/clinical", tags=["clinical"])


@router.post("/query", response_model=ClinicalQueryResponse)
async def clinical_query(
    request: ClinicalQueryRequest,
    current_user: TokenData = Depends(get_current_user),
) -> ClinicalQueryResponse:
    require_patient_access(request.patient_id, current_user)

    try:
        result = await run_clinical_query(
            query=request.query,
            user_role=current_user.role,
            patient_id=request.patient_id,
            thread_id=request.thread_id,
        )

        log_clinical_event(
            trace_id=result.get("trace_id", ""),
            event_type="clinical_query",
            user_role=current_user.role,
            query=request.query,
            metadata={
                "query_type": result.get("query_type", ""),
                "patient_id": request.patient_id,
                "queried_by": current_user.username,
                "overall_confidence": result.get("overall_confidence", 1.0),
                "requires_human_review": result.get("requires_human_review", False),
            },
        )

        # Per-agent cost logging now happens inside run_clinical_query.

        safety_alerts = [SafetyAlert(**a) for a in result.get("safety_alerts", [])]

        lab = None
        if result.get("lab_analysis"):
            try:
                lab = LabAnalysis(**result["lab_analysis"])
            except Exception:
                lab = None

        radiology = None
        if result.get("radiology_analysis"):
            try:
                radiology = RadiologyAnalysis(**result["radiology_analysis"])
            except Exception:
                radiology = None

        allergy = None
        if result.get("allergy_analysis"):
            try:
                allergy = AllergyAnalysis(**result["allergy_analysis"])
            except Exception:
                allergy = None

        agent_costs = {
            k: AgentCost(**v)
            for k, v in result.get("agent_costs", {}).items()
            if isinstance(v, dict)
        }

        extracted_entities = []
        for ent in result.get("extracted_entities", []):
            if isinstance(ent, dict):
                try:
                    extracted_entities.append(ExtractedEntity(**ent))
                except Exception:
                    pass

        return ClinicalQueryResponse(
            response=result["response"],
            query_type=QueryType(result.get("query_type", "general")),
            role=UserRole(current_user.role),
            patient_id=request.patient_id,
            lab_analysis=lab,
            radiology_analysis=radiology,
            allergy_analysis=allergy,
            safety_alerts=safety_alerts,
            sources_used=result.get("sources_used", []),
            trace_id=result.get("trace_id"),
            overall_confidence=result.get("overall_confidence", 1.0),
            requires_human_review=result.get("requires_human_review", False),
            extracted_entities=extracted_entities,
            agent_costs=agent_costs,
        )
    except BudgetExceeded as e:
        logger.warning("clinical_query_budget_exceeded", scope=e.scope)
        raise HTTPException(status_code=429, detail=f"Cost budget exceeded ({e.scope}). Try again later.")
    except ExecutionTimeout:
        logger.warning("clinical_query_timeout")
        raise HTTPException(status_code=504, detail="Clinical query timed out. Please retry.")
    except Exception as e:
        logger.error("clinical_query_failed", error=str(e), exc_info=True)
        raise HTTPException(status_code=500, detail=f"Clinical query failed: {str(e)}")


@router.get("/patients", response_model=list[PatientInfo])
def get_authorized_patients(
    current_user: TokenData = Depends(get_current_user),
) -> list[PatientInfo]:
    result = []
    for pid in current_user.authorized_patient_ids:
        if pid in PATIENTS_INFO:
            info = PATIENTS_INFO[pid]
            result.append(PatientInfo(patient_id=pid, **info))
    return result
