from typing import Annotated

from fastapi import Depends

from app.core.config import Settings, get_settings
from app.rag.document_loader import DocumentLoader
from app.services.knowledge_service import KnowledgeService


def get_document_loader(
    settings: Annotated[Settings, Depends(get_settings)],
) -> DocumentLoader:
    """Provide a document loader instance."""

    return DocumentLoader(settings.knowledge_directory)


def get_knowledge_service(
    loader: Annotated[DocumentLoader, Depends(get_document_loader)],
) -> KnowledgeService:
    """Provide a knowledge service instance."""

    return KnowledgeService(loader)
