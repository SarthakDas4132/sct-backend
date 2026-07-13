from functools import lru_cache
from typing import List
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "TractorOS RTO Module"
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
        default="sqlite:///./rto.db"
    )

    @field_validator("database_url", mode="before")
    @classmethod
    def parse_database_url(cls, value: object) -> str:
        if isinstance(value, str):
            if value.startswith("postgres://"):
                value = value.replace("postgres://", "postgresql://", 1)
            if value.startswith("postgresql://") and "+psycopg2" not in value:
                value = value.replace("postgresql://", "postgresql+psycopg2://", 1)
        return str(value)

    database_echo: bool = False
    cors_origins: List[str] = Field(default_factory=lambda: ["*"])
    api_v1_str: str = "/api/v1"
    secret_key: str = "rto-secret-key-for-jwt-token-authentication-tractoros"
    access_token_expire_minutes: int = 1440
    upload_dir: str = "uploads"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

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
