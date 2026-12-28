
"""
SOGR - Application Configuration
Centralized backend settings.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    # Project information
    PROJECT_NAME: str = "SOGR - Stockpile Optimization API"
    PROJECT_VERSION: str = "1.0.0"
    PROJECT_DESCRIPTION: str = (
        "Backend for stockpile optimization, "
        "geopolitical risk analysis and redistribution."
    )

    # API configuration
    API_PREFIX: str = "/api/v1"
    DEBUG: bool = True

    # Database configuration
    DATABASE_URL: str = "sqlite:///./sogr_database.db"

    # Environment configuration
    ENVIRONMENT: str = "development"

    # Environment configuration
    ENVIRONMENT: str = "development"

    # JWT Authentication Configuration
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )


try:
    settings = Settings()
    print("SOGR configuration loaded successfully.")

except Exception as error:
    raise RuntimeError(
        f"Failed to load SOGR configuration: {error}"
    ) from error
