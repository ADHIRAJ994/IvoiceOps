
"""Central API router for InvoiceOps."""

from fastapi import APIRouter

from app.api.v1 import health


# Create the main API router.
api_router = APIRouter()


# Register health-check routes.
api_router.include_router(
    health.router,
    tags=["Health"],
)
