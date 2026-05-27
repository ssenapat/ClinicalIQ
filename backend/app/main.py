import structlog
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import get_settings
from app.api.routes import clinical, health, auth, notes

logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    s = get_settings()
    logger.info("startup", provider=s.ai_provider, model=s.ai_model)
    try:
        from app.data.ingestion import ingest_documents
        ingest_documents()
    except Exception as e:
        logger.warning("ingestion_skipped", reason=str(e), exc_info=True)
    yield
    logger.info("shutdown")


def create_app() -> FastAPI:
    s = get_settings()
    app = FastAPI(
        title="ClinicalIQ API",
        description="AI-Driven Multi-Role Clinical Intelligence System",
        version="2.0.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=s.origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health.router)
    app.include_router(auth.router, prefix="/api/v1")
    app.include_router(clinical.router, prefix="/api/v1")
    app.include_router(notes.router, prefix="/api/v1")

    return app


app = create_app()
