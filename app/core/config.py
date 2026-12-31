from functools import lru_cache
from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Settings loaded from the environment and an optional .env file."""

    app_name: str = "CV RAG Backend"
    app_version: str = "0.1.0"
    app_env: str = "development"
    app_host: str = "127.0.0.1"
    app_port: int = 8000
    app_debug: bool = True
    knowledge_directory: Path = PROJECT_ROOT / "knowledge"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @field_validator("knowledge_directory")
    @classmethod
    def validate_knowledge_directory(cls, value: Path) -> Path:
        """Validate the knowledge directory."""

        value = (PROJECT_ROOT / value).resolve()

        if not value.exists():
            raise ValueError(f"Knowledge directory does not exist: {value}")

        if not value.is_dir():
            raise ValueError(f"Knowledge directory is not a directory: {value}")

        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()
