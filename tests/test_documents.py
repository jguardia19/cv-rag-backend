import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app
from app.rag.document_registry import get_document_id


@pytest.mark.anyio
async def test_list_documents_returns_success() -> None:
    """Test that the documents endpoint returns a successful response."""

    # 1. Create an ASGI transport.
    transport = ASGITransport(app=app)

    # 2. Create an asynchronous HTTP client.
    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        # 3. Execute the GET request.
        response = await client.get("/api/v1/documents")

    # 4. Validate the HTTP status code.
    assert response.status_code == 200


@pytest.mark.anyio
async def test_list_documents_response_structure() -> None:
    """Test the documents response structure and metadata."""

    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.get("/api/v1/documents")

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, dict)
    assert "total" in data
    assert "documents" in data
    assert isinstance(data["total"], int)
    assert isinstance(data["documents"], list)
    assert data["total"] == 7
    assert data["total"] == len(data["documents"])

    expected_fields = {
        "id",
        "filename",
        "category",
        "language",
        "extension",
        "characters",
    }

    for doc in data["documents"]:
        assert set(doc.keys()) == expected_fields
        assert "content" not in doc


@pytest.mark.anyio
async def test_list_documents_metadata_values() -> None:
    """Test the validity and consistency of document metadata."""

    # 1. Create an ASGI transport.
    transport = ASGITransport(app=app)
    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.get("/api/v1/documents")

    assert response.status_code == 200
    documents = response.json()["documents"]

    document_ids = [doc["id"] for doc in documents]
    document_categories = [doc["category"] for doc in documents]

    assert len(documents) == 7
    # 7. Validate each document's metadata values.
    for doc in documents:
        assert isinstance(doc["id"], str)
        assert isinstance(doc["filename"], str)
        assert isinstance(doc["category"], str)
        assert isinstance(doc["language"], str)
        assert isinstance(doc["extension"], str)
        assert isinstance(doc["characters"], int)
        assert doc["characters"] > 0
        assert get_document_id(doc["category"]) == doc["id"]
        assert doc["filename"] == f"{doc['category']}{doc['extension']}"
        assert doc["language"] in {"en", "es"}
        assert doc["extension"] == ".md"

    assert len(document_ids) == len(set(document_ids))
    assert len(document_categories) == len(set(document_categories))
