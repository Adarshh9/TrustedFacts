"""Application configuration helpers for TrustedFact backend."""
from functools import lru_cache
from typing import List, Optional

from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Settings loaded from environment variables or .env file."""

    fact_check_api_key: Optional[str] = Field(
        default=None, description="Google FactCheckTools API key"
    )
    fact_check_language: str = Field(default="en")
    fact_check_publisher_filter: Optional[str] = Field(
        default=None,
        description=(
            "Optional domain passed to reviewPublisherSiteFilter to limit fact-check sources."
        ),
    )
    fact_check_max_results: int = Field(default=3, ge=1, le=10)
    serp_max_results: int = Field(default=3, ge=1, le=5)
    serp_timeout_seconds: int = Field(default=15)
    allowed_origins: List[str] = Field(
        default_factory=lambda: [
            "http://localhost:5173",
            "http://127.0.0.1:5173",
            "http://localhost:4173",
            "http://localhost:3000",
        ],
        description="CORS origins permitted to call the API.",
    )
    huggingface_model_name: str = Field(
        default="cross-encoder/nli-deberta-v3-small",
        description="Small open-source transformer for entailment scoring.",
    )
    enable_ocr: bool = Field(default=True)
    log_level: str = Field(default="INFO")

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return singleton settings instance."""

    return Settings()
