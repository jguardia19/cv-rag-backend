"""Document registry for the knowledge base."""

from app.core.exceptions import UnregisteredDocumentError

DOCUMENT_IDS: dict[str, str] = {
    "profile": "DOC-001",
    "experience": "DOC-002",
    "technical_skills": "DOC-003",
    "projects": "DOC-004",
    "education": "DOC-005",
    "certifications": "DOC-006",
    "faq": "DOC-007",
}


def is_registered_document(category: str) -> bool:
    """Check whether a document category is registered."""

    return category in DOCUMENT_IDS


def get_document_id(category: str) -> str:
    """Return the registered identifier for a document category."""

    try:
        return DOCUMENT_IDS[category]
    except KeyError as error:
        raise UnregisteredDocumentError(
            f"Document category '{category}' is not registered."
        ) from error
