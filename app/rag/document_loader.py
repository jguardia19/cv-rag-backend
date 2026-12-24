from pathlib import Path

from pydantic import ValidationError

from app.core.exceptions import EmptyDocumentError, UnregisteredDocumentError
from app.rag.document_registry import get_document_id

from app.schemas.knowledge import (
    Document,
    DocumentErrorDetail,
    LoadingSummary,
    LoadingResult,
)


class DocumentLoader:
    """Load documents from a directory and validate them."""

    def __init__(self, directory: Path) -> None:
        """Initialize the document loader."""
        self.directory = directory


    def discover_documents(self) -> list[Path]:
        """Discover documents in the directory."""

        if not self.directory.is_dir():
            return []

        return sorted(
            document
            for document in self.directory.glob("*.md")
            if document.is_file()
        )
