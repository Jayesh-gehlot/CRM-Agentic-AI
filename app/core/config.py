
from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "FastAPI Backend"
    app_version: str = "1.0.0"

    app_env: Literal["development", "testing", "production"] = "development"
    debug: bool = False

    api_v1_prefix: str = "/api/v1"

    host: str = "127.0.0.1"
    port: int = Field(default=8000, ge=1, le=65535)

    log_level: str = "INFO"

    database_url: str = Field(validation_alias="DATABASE_URL")

    admin_email: str = Field(validation_alias="ADMIN_EMAIL")
    admin_full_name: str = Field(validation_alias="ADMIN_FULL_NAME")
    admin_initial_password: str = Field(validation_alias="ADMIN_INITIAL_PASSWORD")

    # JWT settings
    jwt_secret_key: str
    jwt_algorithm: str = "HS256"

    jwt_access_token_expire_minutes: int = 60
    jwt_refresh_token_expire_days: int = 7

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
