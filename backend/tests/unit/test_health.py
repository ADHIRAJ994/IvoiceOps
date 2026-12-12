"""Tests for endpoints that do not require a live database."""

from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.main import app

client = TestClient(app)


def test_root_returns_application_information() -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["application"] == get_settings().app_name
    assert response.json()["docs"] == "/docs"


def test_health_endpoint_returns_ok_without_database() -> None:
    # The liveness endpoint must not depend on PostgreSQL being online.
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "invoiceops-api",
    }
