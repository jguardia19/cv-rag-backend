import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.mark.anyio
async def test_info_returns_success():
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        response = await client.get("/api/v1/info")

    assert response.status_code == 200

    data = response.json()

    assert data["project"] == "CV-RAG-001"
    assert data["name"] == "AI Professional Assistant"
    assert data["description"] == "RAG assistant for professional profile"
    assert data["version"] == "0.1.0"
    assert data["rag_enabled"] is False
    assert data["supported_languages"] == ["es", "en"]

    assert isinstance(data["project"], str)
    assert isinstance(data["rag_enabled"], bool)
    assert isinstance(data["supported_languages"], list)
    assert all(isinstance(lang, str) for lang in data["supported_languages"])
