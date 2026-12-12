from functools import cache
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    log_level: Literal[
        "DEBUG",
        "INFO",
        "WARNING",
        "ERROR",
        "CRITICAL",
    ] = "INFO"

    # database
    db_host: str
    db_port: int = Field(default=5432, ge=1, le=65535)
    db_user: str
    db_password: SecretStr
    db_name: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="RAGAPP_",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


@cache
def get_settings() -> Settings:
    return Settings()
