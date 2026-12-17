
"""Health-check endpoints for InvoiceOps."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.database.session import get_db


# Create a router for health-check endpoints.
router = APIRouter(prefix="/health")


@router.get("")
def health_check():
    """Check whether the API application is running."""

    return {
        "status": "ok",
        "service": "invoiceops-api",
    }


@router.get("/db")
def database_health(db: Session = Depends(get_db)):
    """Check whether PostgreSQL is accessible."""

    try:
        # Execute a lightweight database query.
        db.execute(text("SELECT 1"))

        return {
            "status": "ok",
            "database": "connected",
        }

    except SQLAlchemyError:
        # Return service unavailable if the DB check fails.
        raise HTTPException(
            status_code=503,
            detail={
                "status": "error",
                "database": "disconnected",
            },
        )
