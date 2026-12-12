"""Health and readiness endpoints."""

import logging

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.database.session import engine

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Health"])


@router.get("/health", summary="Check whether the API process is running")
def health_check() -> dict[str, str]:
    """Liveness check: does not depend on PostgreSQL being available."""
    return {"status": "ok", "service": "invoiceops-api"}


@router.get("/health/db", summary="Check PostgreSQL connectivity")
def database_health_check() -> dict[str, str]:
    """Readiness check: execute a lightweight query against PostgreSQL."""
    try:
        # SELECT 1 confirms that the application can establish a DB connection.
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except SQLAlchemyError as exc:
        # Keep connection details out of the HTTP response; log them server-side.
        logger.exception("PostgreSQL health check failed")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is unavailable",
        ) from exc

    return {"status": "ok", "database": "connected"}
