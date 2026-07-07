import os
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    PROJECT_NAME: str = "TractorOS - Procurement & Goods Arrival (Module 1)"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = "supersecretjwtkeyforprocurementmodule1developmentonlychangeinprod"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours

    DATABASE_URL: str = "postgresql+psycopg2://postgres:password@localhost:5432/tractoros"
    
    # Options: "easyocr" | "gemini-multimodal" | "gemini-text" | "mock"
    OCR_PROVIDER: str = "easyocr"
    GEMINI_API_KEY: Optional[str] = None

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )


settings = Settings()

