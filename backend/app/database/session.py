"""SQLAlchemy engine and session configuration for PostgreSQL."""

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings

settings = get_settings()

# pool_pre_ping checks that a pooled connection is still alive before using it.
# This helps the API recover cleanly when PostgreSQL restarts during development.
engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10,
)

# SessionLocal is a factory. Each request gets its own database session.
SessionLocal = sessionmaker(
    bind=engine,
    class_=Session,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
)


def get_db() -> Generator[Session, None, None]:
    """Provide a database session to an API request and always close it."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
