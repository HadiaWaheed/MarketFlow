"""Application configuration loaded from environment variables and a .env file."""

from pathlib import Path

from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

_PROJECT_ROOT = Path(__file__).resolve().parents[3]
_ENV_FILE = _PROJECT_ROOT / ".env"
load_dotenv(_ENV_FILE)


class Settings(BaseSettings):
    """Environment-backed settings for the MarketFlow application."""

    app_name: str = "MarketFlow API"
    database_url: str | None = None
    jwt_secret_key: str | None = None
    jwt_access_token_expire_minutes: int = Field(default=30, gt=0)
    allowed_cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    model_config = SettingsConfigDict(
        env_file=_ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
