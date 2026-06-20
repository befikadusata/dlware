from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import model_validator
from typing import Optional

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True
    )

    APP_NAME: str = "Dlware"
    APP_ENV: str = "development"
    DEBUG: bool = False
    AUTO_CREATE_SCHEMA: bool = False

    # Database - required in production
    DATABASE_URL: str
    
    # Redis - required in production  
    REDIS_URL: str
    
    # Celery
    CELERY_BROKER_URL: Optional[str] = None
    CELERY_RESULT_BACKEND: Optional[str] = None

    # OpenBao
    OPENBAO_URL: str = "http://localhost:8200"
    OPENBAO_TOKEN: str = "dev-only-token"
    OPENBAO_MOUNT_POINT: str = "transit"
    
    # EIMS API
    EIMS_API_BASE_URL: str = "https://api.eims.gov.et/v1"
    EIMS_CLIENT_ID: Optional[str] = None
    EIMS_CLIENT_SECRET: Optional[str] = None
    EIMS_API_KEY: Optional[str] = None
    
    # JWT Authentication
    JWT_SECRET: str = "dev-secret-key"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRY_HOURS: int = 24
    
    # Logging
    LOG_LEVEL: str = "INFO"
    
    # Sentry
    SENTRY_DSN: Optional[str] = None
    SENTRY_TRACES_SAMPLE_RATE: float = 0.1
    SENTRY_PROFILES_SAMPLE_RATE: float = 0.1

    @model_validator(mode="after")
    def validate_production_secrets(self) -> "Settings":
        if self.APP_ENV == "production":
            if self.JWT_SECRET in ["dev-secret-key", "ci-test-secret"]:
                raise ValueError("JWT_SECRET must be set to a secure value in production")
            
            if self.OPENBAO_TOKEN == "dev-only-token":
                raise ValueError("OPENBAO_TOKEN must be set to a secure value in production")
                
            if not self.EIMS_CLIENT_ID or not self.EIMS_CLIENT_SECRET or not self.EIMS_API_KEY:
                raise ValueError("EIMS credentials must be fully configured in production")
        return self

settings = Settings()
