import httpx
import pytest

from app.core.config import get_settings
from app.main import app

pytestmark = pytest.mark.anyio

EXPECTED_HEALTH = {
    "status": "ok",
    "service": "CV RAG Backend",
    "version": "0.1.0",
    "environment": "development",
}


async def get_json(path: str) -> httpx.Response:
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(
        transport=transport,
        base_url="http://testserver",
    ) as client:
        return await client.get(path)


async def test_health_returns_foundation_contract() -> None:
    response = await get_json("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == EXPECTED_HEALTH


async def test_health_reflects_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_NAME", "Custom Service")
    monkeypatch.setenv("APP_VERSION", "9.9.9")
    monkeypatch.setenv("APP_ENV", "test")
    get_settings.cache_clear()
    try:
        response = await get_json("/api/v1/health")
    finally:
        get_settings.cache_clear()

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "Custom Service",
        "version": "9.9.9",
        "environment": "test",
    }


async def test_openapi_documents_health() -> None:
    response = await get_json("/openapi.json")

    assert response.status_code == 200
    schema = response.json()
    operation = schema["paths"]["/api/v1/health"]["get"]
    assert schema["info"]["title"] == "CV RAG Backend"
    assert schema["info"]["version"] == "0.1.0"
    assert operation["responses"]["200"]


async def test_swagger_and_redoc_are_served() -> None:
    docs = await get_json("/docs")
    redoc = await get_json("/redoc")

    assert docs.status_code == 200
    assert "text/html" in docs.headers["content-type"]
    assert redoc.status_code == 200
    assert "text/html" in redoc.headers["content-type"]
