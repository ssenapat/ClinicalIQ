from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

# Walk up from this file to find the .env at the project root
_HERE = Path(__file__).resolve()
_PROJECT_ROOT = _HERE.parents[2]  # backend/app/config.py -> clinicaliq/
_ENV_FILE = _PROJECT_ROOT / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(_ENV_FILE),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # AI Model
    ai_provider: str = "anthropic"  # anthropic | openai | bedrock
    # Full model for deep clinical analysis
    ai_model: str = "claude-haiku-4-5-20251001"
    # Lightweight model for routing and NER — leave empty to reuse ai_model
    ai_routing_model: str = ""
    # Bedrock uses the standard AWS credential chain (SSO/env/role); region below
    aws_region: str = "ap-south-1"
    ai_max_tokens: int = 2048
    ai_temperature: float = 0.1

    # Performance telemetry and budgets (see docs/TELEMETRY.md)
    telemetry_enabled: bool = True
    # Local file copy of telemetry events (JSON lines). Relative paths resolve under backend/.
    # Empty string disables it. It is skipped automatically on AWS Lambda (stdout -> CloudWatch).
    telemetry_log_file: str = "logs/telemetry.jsonl"
    execution_timeout_seconds: float = 60.0
    max_cost_per_request_usd: float = 0.10
    max_cost_per_day_usd: float = 5.0
    anthropic_api_key: str = ""
    openai_api_key: str = ""

    # ChromaDB
    # Local persistent store. Relative paths resolve under backend/.
    chroma_persist_dir: str = "data/chroma"
    chroma_collection_name: str = "clinical_documents"

    # Langfuse
    langfuse_secret_key: str = ""
    langfuse_public_key: str = ""
    langfuse_base_url: str = "https://us.cloud.langfuse.com"

    # Auth
    jwt_secret: str = "clinicaliq-dev-secret-change-in-production"
    jwt_expire_minutes: int = 480  # 8 hours

    # App
    app_env: str = "development"
    app_port: int = 12000
    log_level: str = "INFO"
    allowed_origins: str = "http://localhost:6153,http://localhost:3000"

    @property
    def origins_list(self) -> list[str]:
        return [o.strip() for o in self.allowed_origins.split(",")]


@lru_cache
def get_settings() -> Settings:
    return Settings()
