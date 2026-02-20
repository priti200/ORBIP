"""
Configuration for the platform.

All the tunable parameters live here - risk scoring weights,
thresholds for priority categories, database settings, etc.
You can override these with environment variables.
"""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Main settings - can be overridden via .env file"""

    # app info
    APP_NAME: str = "ORBIP - Operational Risk & Business Impact Intelligence Platform"
    VERSION: str = "1.0.0"
    DEBUG: bool = False

    # database connection
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/orbip"

    # risk scoring weights - tune these to adjust how risk scores are calculated
    RISK_WEIGHT_SEVERITY: float = 1.0
    RISK_WEIGHT_ESCALATION_DELAY: float = 0.5
    RISK_WEIGHT_RECURRENCE: float = 2.0
    RISK_WEIGHT_SLA_BREACH: float = 5.0
    RISK_WEIGHT_CRITICALITY: float = 3.0

    # how far back to look for recurring incidents
    RECURRENCE_LOOKBACK_DAYS: int = 90

    # priority thresholds - risk scores above these get labeled accordingly
    PRIORITY_CRITICAL_THRESHOLD: float = 50.0
    PRIORITY_HIGH_THRESHOLD: float = 30.0
    PRIORITY_MEDIUM_THRESHOLD: float = 15.0
    # anything below medium is low priority

    # ROI thresholds - categorize preventive actions by return on investment
    ROI_EXCELLENT_THRESHOLD: float = 200.0  # 200% ROI or better
    ROI_GOOD_THRESHOLD: float = 100.0       # 100-200% ROI
    ROI_FAIR_THRESHOLD: float = 50.0        # 50-100% ROI
    # below 50% is poor ROI

    AI_SERVICE_ENABLED: bool = True
    AI_API_BASE_URL: str = "https://api.groq.com/openai/v1/chat/completions"
    AI_MODEL_NAME: str = "llama-3.3-70b-versatile"
    AI_API_KEY: Optional[str] = None
    AI_MAX_RETRIES: int = 3
    AI_TIMEOUT_SECONDS: int = 30

    # CORS for frontend
    CORS_ORIGINS: list = ["http://localhost:5173", "http://localhost:3000"]
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# single global instance
settings = Settings()

