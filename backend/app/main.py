"""InvoiceOps FastAPI application entry point."""

from fastapi import FastAPI

from app.api.router import api_router
from app.core.config import get_settings

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "Backend API for InvoiceOps, an invoice processing and verification "
        "platform."
    ),
)

# Keep versioned business endpoints grouped under /api/v1.
app.include_router(api_router, prefix=settings.api_v1_prefix)


@app.get("/", tags=["Root"], summary="API information")
def root() -> dict[str, str]:
    """Return basic service information."""
    return {
        "application": settings.app_name,
        "version": settings.app_version,
        "docs": "/docs",
        "health": f"{settings.api_v1_prefix}/health",
    }
