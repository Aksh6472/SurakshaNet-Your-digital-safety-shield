"""
SurakshaNet — Configuration Module
Loads environment variables and provides typed configuration to all services.
Credentials are loaded from environment variables or Secret Manager, never from source code.
"""

import os
from typing import List, Optional
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # --- Application ---
    APP_ENV: str = "development"
    APP_PORT: int = 8000
    APP_HOST: str = "0.0.0.0"
    LOG_LEVEL: str = "INFO"
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:8080"

    # --- Google Cloud ---
    GCP_PROJECT_ID: str = ""
    GCP_REGION: str = "asia-south1"

    # --- Gemini API ---
    GEMINI_API_KEY: str = ""

    # --- Safe Browsing ---
    SAFE_BROWSING_API_KEY: str = ""

    # --- Firebase ---
    FIREBASE_PROJECT_ID: str = ""
    FIREBASE_STORAGE_BUCKET: str = ""

    # --- Redis ---
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_PASSWORD: str = ""

    # --- BigQuery ---
    BIGQUERY_DATASET: str = "surakshanet_data"

    # --- Cloud Storage ---
    MEDIA_BUCKET_NAME: str = "surakshanet-media-uploads"

    # --- Rate Limiting ---
    RATE_LIMIT_PER_MINUTE: int = 30

    # --- Media Processing Limits ---
    MAX_IMAGE_SIZE_MB: int = 10
    MAX_AUDIO_SIZE_MB: int = 25
    MAX_VIDEO_SIZE_MB: int = 100
    MAX_AUDIO_DURATION_SECONDS: int = 300
    MAX_VIDEO_DURATION_SECONDS: int = 120

    @property
    def cors_origin_list(self) -> List[str]:
        """Parse CORS origins from comma-separated string."""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]

    @property
    def is_production(self) -> bool:
        return self.APP_ENV == "production"

    @property
    def redis_url(self) -> str:
        if self.REDIS_PASSWORD:
            return f"redis://:{self.REDIS_PASSWORD}@{self.REDIS_HOST}:{self.REDIS_PORT}/0"
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/0"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


# Singleton settings instance
settings = Settings()
