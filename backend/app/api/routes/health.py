from fastapi import APIRouter
from app.models.schemas import HealthResponse
from app.config import get_settings

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    s = get_settings()
    return HealthResponse(
        status="healthy",
        model=s.ai_model,
        provider=s.ai_provider,
    )


@router.get("/")
def root():
    return {"message": "ClinicalIQ API", "docs": "/docs"}
