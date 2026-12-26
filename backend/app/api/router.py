
"""Central API router for InvoiceOps."""

from fastapi import APIRouter

from app.api.v1 import health, invoices


# Main API router.
api_router = APIRouter()


# Register health-check endpoints.
api_router.include_router(
    health.router,
    tags=["Health"],
)


# Register invoice endpoints.
api_router.include_router(
    invoices.router,
)
