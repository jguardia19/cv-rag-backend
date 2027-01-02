from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.dependencies import get_knowledge_service
from app.schemas.documents import DocumentListResponse, DocumentMetadata
from app.services.knowledge_service import KnowledgeService

router = APIRouter(prefix="/documents", tags=["Documents"])


@router.get("", response_model=DocumentListResponse)
def list_documents(
    service: Annotated[
        KnowledgeService,
        Depends(get_knowledge_service),
    ],
) -> DocumentListResponse:
    """Return the knowledge base document metadata."""

    # 1. Get all documents from the knowledge service.
    documents = service.get_documents()

    # 2. Convert each Document into DocumentMetadata.
    metadata_list = [
        DocumentMetadata(
            id=document.id,
            filename=document.filename,
            category=document.category,
            language=document.language,
            extension=document.extension,
            characters=document.characters,
        )
        for document in documents
    ]
    # 3. Create and return a DocumentListResponse.
    return DocumentListResponse(
        total=len(metadata_list),
        documents=metadata_list,
    )
