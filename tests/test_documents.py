from pathlib import Path

import pytest
from httpx import ASGITransport, AsyncClient

from app.core.config import Settings, get_settings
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


@pytest.mark.anyio
async def test_documents_summary_returns_success() -> None:
    """Test that the documents summary endpoint returns success."""

    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.get("/api/v1/documents/summary")

    assert response.status_code == 200


@pytest.mark.anyio
async def test_documents_summary_response_structure() -> None:
    """Test the documents summary structure and consistency."""

    # 1. Create an ASGI transport.
    transport = ASGITransport(app=app)
    # 2. Create an asynchronous HTTP client.
    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        response = await client.get("/api/v1/documents/summary")

    # 4. Validate the HTTP status code.
    assert response.status_code == 200

    # 5. Extract the JSON response.
    data = response.json()

    # 6. Validate the response structure.
    assert isinstance(data, dict)
    expected_fields = {
        "discovered",
        "processed",
        "failed",
    }
    assert set(data.keys()) == expected_fields
    assert isinstance(data["discovered"], int)
    assert isinstance(data["processed"], int)
    assert isinstance(data["failed"], int)

    assert data["discovered"] == 7
    assert data["processed"] == 7
    assert data["failed"] == 0

    assert data["discovered"] >= 0
    assert data["processed"] >= 0
    assert data["failed"] >= 0

    assert data["discovered"] == data["processed"] + data["failed"]


@pytest.mark.anyio
async def test_documents_summary_empty_knowledge_base(
    tmp_path: Path,
) -> None:
    """Test the documents summary with an empty knowledge base."""

    def override_settings() -> Settings:
        """Provide isolated settings for testing"""

        return Settings(knowledge_directory=tmp_path)

    try:
        app.dependency_overrides[get_settings] = override_settings
        transport = ASGITransport(app=app)
        async with AsyncClient(
            transport=transport,
            base_url="http://test",
        ) as client:
            response = await client.get("/api/v1/documents/summary")

            assert response.status_code == 200

            data = response.json()

            assert isinstance(data, dict)

            assert data == {
                "discovered": 0,
                "processed": 0,
                "failed": 0,
            }
    finally:
        app.dependency_overrides.pop(get_settings, None)


@pytest.mark.anyio
async def test_documents_summary_with_invalid_documents(
    tmp_path: Path,
) -> None:
    """Test the documents summary with valid and invalid documents."""

    (tmp_path / "profile.md").write_text(
        "Professional profile",
        encoding="utf-8",
    )
    (tmp_path / "projects.md").write_text(
        "Professional projects",
        encoding="utf-8",
    )

    (tmp_path / "education.md").write_text(
        "",
        encoding="utf-8",
    )

    (tmp_path / "faq.md").write_bytes(b"\xff\xfe\xfd")

    (tmp_path / "notes.md").write_text(
        "Professional resume",
        encoding="utf-8",
    )

    def override_settings() -> Settings:
        """Provide isolated settings for testing"""

        return Settings(knowledge_directory=tmp_path)

    # 6. Start a try block.
    try:
        app.dependency_overrides[get_settings] = override_settings
        transport = ASGITransport(app=app)
        async with AsyncClient(
            transport=transport,
            base_url="http://test",
        ) as client:
            response = await client.get("/api/v1/documents/summary")

            assert response.status_code == 200

            data = response.json()

            assert isinstance(data, dict)

            assert data == {
                "discovered": 5,
                "processed": 2,
                "failed": 3,
            }

            assert data["discovered"] == data["processed"] + data["failed"]
    finally:
        app.dependency_overrides.pop(get_settings, None)
