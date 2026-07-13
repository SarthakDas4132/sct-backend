from functools import lru_cache
from typing import List

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Inventory Billing Service"
    debug: bool = False

    @field_validator("debug", mode="before")
    @classmethod
    def parse_debug(cls, value: object) -> bool:
        if isinstance(value, bool):
            return value
        if isinstance(value, str):
            return value.lower() in {"true", "1", "yes"}
        return bool(value)
    database_url: str = Field(
        default="postgresql+psycopg2://postgres:postgres@localhost:5432/inventory_billing"
    )
    database_echo: bool = False

    @field_validator("database_url", mode="before")
    @classmethod
    def fix_postgres_url(cls, value: object) -> str:
        """Render.com gives postgres:// but SQLAlchemy needs postgresql+psycopg2://"""
        v = str(value)
        if v.startswith("postgres://"):
            v = v.replace("postgres://", "postgresql+psycopg2://", 1)
        elif v.startswith("postgresql://"):
            v = v.replace("postgresql://", "postgresql+psycopg2://", 1)
        return v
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
    api_v1_str: str = "/api/v1"
    secret_key: str = "changeme-use-a-long-random-secret-in-production"
    access_token_expire_minutes: int = 60 * 24

    OCR_PROVIDER: str = "mock"
    GEMINI_API_KEY: str | None = None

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
