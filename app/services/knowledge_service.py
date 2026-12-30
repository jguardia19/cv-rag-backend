from app.rag.document_loader import DocumentLoader
from app.schemas.knowledge import (
    Document,
    DocumentErrorDetail,
    LoadingResult,
    LoadingSummary,
)


class KnowledgeService:
    """Manage the professional knowledge base."""

    def __init__(self, loader: DocumentLoader) -> None:
        """Initialize the knowledge service."""

        self.loader = loader

    def load_knowledge(self) -> LoadingResult:
        """Load the knowledge base documents."""

        return self.loader.load_documents()

    def get_documents(self) -> list[Document]:
        """Get the knowledge base documents."""

        return self.load_knowledge().documents

    def get_document_by_id(self, document_id: str) -> Document | None:
        """Return a document by its registered identifier."""

        return next(
            (
                document
                for document in self.get_documents()
                if document.id == document_id
            ),
            None,
        )

    def get_document_by_category(self, category: str) -> Document | None:
        """Return a document by its category."""

        return next(
            (
                document
                for document in self.get_documents()
                if document.category == category
            ),
            None,
        )

    def get_summary(self) -> LoadingSummary:
        """Return the knowledge base loading summary."""

        return self.load_knowledge().summary

    def get_errors(self) -> list[DocumentErrorDetail]:
        """Return the knowledge base loading errors."""

        return self.load_knowledge().errors
