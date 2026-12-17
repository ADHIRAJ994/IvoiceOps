
"""Application configuration for InvoiceOps."""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


# Locate backend directory.
BACKEND_DIR = Path(__file__).resolve().parents[2]

# Environment configuration file.
ENV_FILE = BACKEND_DIR / ".env"


class Settings(BaseSettings):

    # Application information
    app_name: str = "InvoiceOps API"
    app_version: str = "0.1.0"
    environment: str = "development"

    # API configuration
    api_v1_prefix: str = "/api/v1"

    # Database configuration
    database_url: str = (
        "postgresql+psycopg://invoiceops_user:"
        "local_dev_only_change_me@localhost:15432/invoiceops_db"
    )

    # Invoice storage configuration
    upload_dir: Path = BACKEND_DIR / "storage" / "invoices"

    # Maximum invoice upload size: 10 MB
    max_upload_size_bytes: int = 10 * 1024 * 1024

    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached application settings."""

    return Settings()
