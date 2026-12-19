class DocumentError(Exception):
    """Base exception for document-related errors."""

    pass


class EmptyDocumentError(DocumentError):
    """Raised when a document has no content."""

    pass


class UnregisteredDocumentError(DocumentError):
    """Raised when a document is not registered."""

    pass
