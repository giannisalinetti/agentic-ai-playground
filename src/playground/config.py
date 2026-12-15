"""Settings, read from environment variables or the .env file."""

from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT / ".env", env_ignore_empty=True, extra="ignore")

    anthropic_api_key: SecretStr | None = None
    playground_model: str = "claude-haiku-5-5"
    playground_provider: str = "anthropic"  # used from lab 04 on


settings = Settings()
