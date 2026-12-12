"""Application configuration.

Settings are read from environment variables, with backend/.env as a local
Development fallback. In deployed environments, configure real environment
variables or a secrets manager instead of committing a .env file.
"""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# Resolve the .env file relative to this Python file so configuration works
# whether Uvicorn is started from the repository root or backend directory.
BACKEND_DIR = Path(__file__).resolve().parents[2]
ENV_FILE = BACKEND_DIR / ".env"


class Settings(BaseSettings):
    """Typed settings used throughout the InvoiceOps backend."""

    app_name: str = "InvoiceOps API"
    app_version: str = "0.1.0"
    environment: str = "development"
    api_v1_prefix: str = "/api/v1"

    # A local default keeps imports and basic health checks straightforward.
    # Set DATABASE_URL in backend/.env before checking database connectivity.
    database_url: str = (
        "postgresql+psycopg://invoiceops_user:local_dev_only_change_me"
        "@localhost:5432/invoiceops_db"
    )

    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return one cached settings object for the application process."""
    return Settings()
