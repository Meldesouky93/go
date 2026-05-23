from pydantic_settings import BaseSettings
from functools import lru_cache
import os
from typing import Optional

class Settings(BaseSettings):
    # App Settings
    APP_NAME: str = "EECS Certificate Platform"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    DEBUG: bool = ENVIRONMENT == "development"
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    # Server Settings
    API_HOST: str = os.getenv("API_HOST", "0.0.0.0")
    API_PORT: int = int(os.getenv("API_PORT", "8000"))
    
    # Database Settings
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql://eecs_admin:SecurePass123!@localhost:5432/eecs_db"
    )
    SQLALCHEMY_ECHO: bool = False
    
    # Redis Settings
    REDIS_URL: str = os.getenv(
        "REDIS_URL",
        "redis://:RedisPass123!@localhost:6379/0"
    )
    REDIS_CACHE_EXPIRY: int = 3600  # 1 hour
    
    # Security Settings
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-super-secret-key-change-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # EECS Settings
    REGISTRY_CODE: str = os.getenv("REGISTRY_CODE", "GO")
    COMPETENT_AUTHORITY: str = os.getenv("COMPETENT_AUTHORITY", "AUTHORITY")
    COUNTRY_CODE: str = os.getenv("COUNTRY_CODE", "GR")
    
    # Hub Settings
    AIB_HUB_URL: str = os.getenv("AIB_HUB_URL", "https://hub.aib-net.org")
    AIB_HUB_USERNAME: str = os.getenv("AIB_HUB_USERNAME", "")
    AIB_HUB_PASSWORD: str = os.getenv("AIB_HUB_PASSWORD", "")
    
    # XSD Schema Paths
    XSD_EXPORTENV71_PATH: str = "/app/xsd/exportenv71.xsd"
    XSD_EXPORTENV80_PATH: str = "/app/xsd/exportenv80.xsd"
    XSD_ANSWER_PATH: str = "/app/xsd/answerv71.xsd"
    
    # Performance Settings
    MAX_CERTIFICATE_BUNDLES_PER_TRANSFER: int = 5000
    MAX_TRANSFERS_PER_MINUTE: int = 10
    TRANSFER_TIMEOUT_MINUTES: int = 1440  # 24 hours
    
    # Compliance Settings
    CERTIFICATE_IMMUTABLE: bool = True
    ENABLE_AUDIT_TRAIL: bool = True
    AUDIT_RETENTION_YEARS: int = 7

@lru_cache()
def get_settings() -> Settings:
    return Settings()

settings = get_settings()
