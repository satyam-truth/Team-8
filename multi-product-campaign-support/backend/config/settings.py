"""Backend configuration settings."""
from functools import lru_cache
from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Application
    APP_NAME: str = "Multi-Product Campaign Support"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = True
    ENVIRONMENT: str = "development"

    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # CORS
    CORS_ORIGINS: List[str] = Field(
        default=["http://localhost:3000", "http://127.0.0.1:3000"],
        description="Allowed CORS origins"
    )

    # Google Ads API
    GOOGLE_ADS_DEVELOPER_TOKEN: Optional[str] = None
    GOOGLE_ADS_CLIENT_ID: Optional[str] = None
    GOOGLE_ADS_CLIENT_SECRET: Optional[str] = None
    GOOGLE_ADS_REFRESH_TOKEN: Optional[str] = None
    GOOGLE_ADS_LOGIN_CUSTOMER_ID: Optional[str] = None
    GOOGLE_ADS_USE_MOCK: bool = True

    # LLM Configuration
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_BASE_URL: str = "https://api.openai.com/v1"
    PRIMARY_MODEL: str = "gpt-4o"
    FALLBACK_MODEL: str = "gpt-4o-mini"
    REASONING_MODEL: str = "gpt-4o"
    EMBEDDING_MODEL: str = "text-embedding-3-large"
    LLM_TEMPERATURE: float = 0.1
    LLM_MAX_TOKENS: int = 4000

    # Feature Flags
    USE_MOCK_DATA: bool = True
    ENABLE_SELF_SERVICE: bool = True
    ENABLE_SELF_HEAL: bool = True
    ENABLE_AGENT_ASSISTED: bool = True
    ENABLE_AUDIT_LOGGING: bool = True
    ENABLE_KNOWLEDGE_BASE: bool = True

    # Guardrails
    SELF_SERVICE_MAX_CAMPAIGNS: int = 1
    SELF_HEAL_MAX_CAMPAIGNS: int = 3
    SELF_HEAL_MAX_BID_CHANGE_PCT: float = 15.0
    SELF_HEAL_MAX_BUDGET_CHANGE_PCT: float = 20.0
    SELF_HEAL_MIN_CONFIDENCE: float = 70.0
    SELF_HEAL_REQUIRE_STAT_SIGNIFICANCE: bool = True

    # Risk Thresholds
    RISK_CRITICAL_THRESHOLD: float = 80.0
    RISK_HIGH_THRESHOLD: float = 60.0
    RISK_MEDIUM_THRESHOLD: float = 40.0

    # Mock Data
    MOCK_DATA_DIR: str = "./data"

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


# Export singleton
settings = get_settings()