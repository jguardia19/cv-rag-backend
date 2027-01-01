from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from app.api.dependencies import (
    get_document_loader,
    get_knowledge_service,
)
from app.core.config import Settings, get_settings
from app.rag.document_loader import DocumentLoader
from app.services.knowledge_service import KnowledgeService


def test_get_document_loader(tmp_path: Path) -> None:
    """Test the get_document_loader function."""

    settings = Settings(knowledge_directory=tmp_path)
    document_loader = get_document_loader(settings)

    assert isinstance(document_loader, DocumentLoader)
    assert document_loader.directory == tmp_path


def test_get_document_loader_creates_new_instances(
    tmp_path: Path,
) -> None:
    """Test that each call creates a new document loader."""

    settings = Settings(knowledge_directory=tmp_path)

    loader_1 = get_document_loader(settings)
    loader_2 = get_document_loader(settings)

    assert isinstance(loader_1, DocumentLoader)
    assert isinstance(loader_2, DocumentLoader)

    assert loader_1 is not loader_2
    assert loader_1.directory == loader_2.directory
    assert loader_1.directory == tmp_path


def test_get_knowledge_service(tmp_path: Path) -> None:
    """Test the get_knowledge_service function."""

    settings = Settings(knowledge_directory=tmp_path)
    loader = get_document_loader(settings)
    service = get_knowledge_service(loader)

    assert isinstance(service, KnowledgeService)
    assert service.loader is loader


def test_get_knowledge_service_creates_new_instances(
    tmp_path: Path,
) -> None:
    """Test that each call creates a new knowledge service."""

    settings = Settings(knowledge_directory=tmp_path)
    loader = get_document_loader(settings)

    service_1 = get_knowledge_service(loader)
    service_2 = get_knowledge_service(loader)

    assert isinstance(service_1, KnowledgeService)
    assert isinstance(service_2, KnowledgeService)

    assert service_1 is not service_2
    assert service_1.loader is loader
    assert service_2.loader is loader


def test_knowledge_service_dependency_integration() -> None:
    """Test automatic dependency resolution with FastAPI."""

    app = FastAPI()

    # 1. Create a test endpoint.
    @app.get("/test/knowledge")
    def get_knowledge(
        service: Annotated[
            KnowledgeService,
            Depends(get_knowledge_service),
        ],
    ) -> dict[str, bool | int]:
        """Test endpoint for knowledge service."""

        result = service.load_knowledge()

        return {
            "valid_service": isinstance(service, KnowledgeService),
            "valid_loader": isinstance(service.loader, DocumentLoader),
            "directory_matches": (
                service.loader.directory == get_settings().knowledge_directory
            ),
            "discovered": result.summary.discovered,
            "processed": result.summary.processed,
            "failed": result.summary.failed,
        }

    client = TestClient(app)
    response = client.get("/test/knowledge")
    assert response.status_code == 200
    assert response.json() == {
        "valid_service": True,
        "valid_loader": True,
        "directory_matches": True,
        "discovered": 7,
        "processed": 7,
        "failed": 0,
    }


def test_knowledge_service_dependency_override(
    tmp_path: Path,
) -> None:
    """Test dependency overrides with an isolated knowledge base."""

    app = FastAPI()

    # 1 create temporary documents
    (tmp_path / "profile.md").write_text(
        "Professional profile",
        encoding="utf-8",
    )

    (tmp_path / "projects.md").write_text(
        "Professional projects",
        encoding="utf-8",
    )

    # 2 create replacement settings.
    def override_settings() -> Settings:
        """Provide isolated settings for testing"""

        return Settings(knowledge_directory=tmp_path)

    # 3 Overrride get_settings
    app.dependency_overrides[get_settings] = override_settings

    # 4 create test endpoint.
    @app.get("/test/knowledge")
    def get_knowledge(
        service: Annotated[
            KnowledgeService,
            Depends(get_knowledge_service),
        ],
    ) -> dict[str, int]:
        """Test endpoint for knowledge service."""

        result = service.load_knowledge()

        return {
            "discovered": result.summary.discovered,
            "processed": result.summary.processed,
            "failed": result.summary.failed,
        }

    try:
        # 5. Execute the HTTP request.
        client = TestClient(app)
        response = client.get("/test/knowledge")

        # 6 Validate the response
        assert response.status_code == 200

        assert response.json() == {"discovered": 2, "processed": 2, "failed": 0}

    finally:
        # 7. Cleanup: Remove the dependency override.
        app.dependency_overrides.clear()
