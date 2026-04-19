from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class AppSettings(BaseSettings):
    """Application configuration from environment (no secrets in repo)."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    neo4j_uri: str
    neo4j_user: str
    neo4j_password: str
    dev_allow_x_user_id: bool = False
    frontend_origin: str = "http://localhost:5173"
