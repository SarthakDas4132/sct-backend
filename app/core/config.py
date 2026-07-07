<<<<<<< HEAD
from functools import lru_cache
from typing import List

from pydantic import Field, field_validator
=======
import os
from typing import Optional
>>>>>>> 8e92e3e1a77976101eee7ce21bf024e3038a07ea
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
<<<<<<< HEAD
    app_name: str = "Inventory Billing Service"
    debug: bool = False
    database_url: str = Field(
        default="postgresql+psycopg2://postgres:postgres@localhost:5432/inventory_billing"
    )
    database_echo: bool = False
    cors_origins: List[str] = Field(default_factory=lambda: ["*"])
    low_stock_threshold: int = 10
    company_name: str = "Mahindra Tractors."
    company_address: str = "123 Market Road, Business City"
    company_phone: str = "+91-7248961513"
    company_email: str = "mahindratractors@gmail.com"
    public_base_url: str = "http://localhost:8000"
    default_warranty_months: int = 12
    product_image_upload_dir: str = "uploads/products"
    warranty_document_upload_dir: str = "uploads/warranties"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: object) -> list[str]:
        if value is None or value == "":
            return ["*"]
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return list(value)


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
=======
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

>>>>>>> 8e92e3e1a77976101eee7ce21bf024e3038a07ea
