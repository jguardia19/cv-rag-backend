from pathlib import Path

from pydantic import ValidationError

from app.core.exceptions import EmptyDocumentError, UnregisteredDocumentError
from app.rag.document_registry import get_document_id
from app.schemas.knowledge import (
    Document,
    DocumentErrorDetail,
    LoadingResult,
    LoadingSummary,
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
            document for document in self.directory.glob("*.md") if document.is_file()
        )

    def read_document(self, file_path: Path) -> str:
        """Read a document from a file."""

        content = file_path.read_text(encoding="utf-8")

        if not content.strip():
            raise EmptyDocumentError(f"Document '{file_path.name}' is empty.")

        return content

    def build_metadata(self, file_path: Path, content: str) -> Document:
        """Build a validated document from its metadata and content."""

        return Document(
            id=get_document_id(file_path.stem),
            filename=file_path.name,
            category=file_path.stem,
            language="en",
            extension=file_path.suffix,
            characters=len(content),
            content=content,
        )

    def build_error(self, file_path: Path, error: Exception) -> DocumentErrorDetail:
        """Build a structured document processing error."""

        return DocumentErrorDetail(
            filename=file_path.name,
            category=file_path.stem,
            error_type=type(error).__name__,
            message=str(error),
        )

    def load_documents(self) -> LoadingResult:
        """Load and validate all documents in the directory."""

        documents: list[Document] = []
        errors: list[DocumentErrorDetail] = []

        files = self.discover_documents()

        for file_path in files:
            try:
                content = self.read_document(file_path)

                document = self.build_metadata(file_path, content)

                documents.append(document)

            except (
                OSError,
                UnicodeDecodeError,
                EmptyDocumentError,
                UnregisteredDocumentError,
                ValidationError,
            ) as error:
                errors.append(self.build_error(file_path, error))

        summary = LoadingSummary(
            discovered=len(files),
            processed=len(documents),
            failed=len(errors),
        )

        return LoadingResult(
            documents=documents,
            errors=errors,
            summary=summary,
        )
