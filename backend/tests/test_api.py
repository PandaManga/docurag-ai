import pytest

from fastapi.testclient import TestClient

from app.main import app
from app.core.config import get_settings


@pytest.fixture
def client():
    """Create a test client with the application lifecycle enabled."""
    with TestClient(app) as test_client:
        yield test_client


def test_root_endpoint(client):

    settings = get_settings()

    response = client.get("/")

    assert response.status_code == 200

    assert response.json() == {
        "message": f"Welcome to {settings.app_name}",
        "version": settings.app_version
    }


def test_health_check(client):

    settings = get_settings()

    response = client.get("/health")

    assert response.status_code == 200

    assert response.json() == {
        "status": "healthy",
        "service": settings.app_name,
        "version": settings.app_version
    }


def test_nonexistent_endpoint(client):

    response = client.get("/nonexistent")

    assert response.status_code == 404
    assert response.json()["detail"] == "Not Found"


def test_openapi_schema(client):

    response = client.get("/openapi.json")

    assert response.status_code == 200

    schema = response.json()

    assert "/" in schema["paths"]
    assert "/health" in schema["paths"]
    assert "get" in schema["paths"]["/health"]


def test_cors_allowed_origin(client):

    origin = "http://localhost:5173"

    # Simulate a browser CORS preflight request.
    response = client.options(
        "/health",
        headers={
            "Origin": origin,
            "Access-Control-Request-Method": "GET"
        }
    )

    assert response.status_code == 200

    assert response.headers[
        "access-control-allow-origin"
    ] == origin
