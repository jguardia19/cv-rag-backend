from pathlib import Path

from pydantic import ValidationError
from scripts.explore_pydantic import (
    Document,
    DocumentErrorDetail,
    LoadingResult,
    LoadingSummary,
)

KNOWLEDGE_PATH = Path("knowledge")

DOCUMENT_IDS = {
    "profile": "DOC-001",
    "experience": "DOC-002",
    "technical_skills": "DOC-003",
    "projects": "DOC-004",
    "education": "DOC-005",
    "certifications": "DOC-006",
    "faq": "DOC-007",
}


class DocumentError(Exception):
    """Base exception for document-related errors."""

    pass


class EmptyDocumentError(DocumentError):
    """Raised when a document has no content."""

    pass


class UnregisteredDocumentError(DocumentError):
    """Raised when a document is not registered."""

    pass


def discover_documents(directory: Path) -> list[Path]:
    """Discover Markdown documents in a directory"""

    if not directory.is_dir():
        return []

    return sorted(document for document in directory.glob("*.md") if document.is_file())


def read_document(file_path: Path) -> str:
    """Read the content of a Markdown document"""

    if not file_path.is_file():
        raise FileNotFoundError(f"Document not found or invalid: {file_path}")

    content = file_path.read_text(encoding="utf-8")

    if not content.strip():
        raise EmptyDocumentError(f"Document is empty: {file_path.name}")

    return content


def build_metadata(file_path: Path, content: str) -> Document:
    """Build a validated document model."""

    return Document(
        id=DOCUMENT_IDS[file_path.stem],
        filename=file_path.name,
        category=file_path.stem,
        language="en",
        extension=file_path.suffix,
        characters=len(content),
        content=content,
    )


def build_error(file_path: Path, error: Exception) -> DocumentErrorDetail:
    """Build a validated document error model."""

    return DocumentErrorDetail(
        filename=file_path.name,
        category=file_path.stem,
        error_type=type(error).__name__,
        message=str(error),
    )


def load_documents(directory: Path) -> LoadingResult:
    """Load and structure all registered documents."""

    documents = discover_documents(directory)

    metadata_list: list[Document] = []
    error_list: list[DocumentErrorDetail] = []

    for document in documents:
        try:
            if document.stem not in DOCUMENT_IDS:
                raise UnregisteredDocumentError(
                    f"Document is not registered: {document.name}"
                )

            content = read_document(document)
            metadata = build_metadata(document, content)

        except FileNotFoundError as error:
            print(f"File not found [{document.name}]: {error}")
            error_data = build_error(document, error)
            error_list.append(error_data)

        except PermissionError as error:
            print(f"Permission denied [{document.name}]: {error}")
            error_data = build_error(document, error)
            error_list.append(error_data)

        except UnicodeDecodeError as error:
            print(f"Invalid encoding [{document.name}]: {error}")
            error_data = build_error(document, error)
            error_list.append(error_data)

        except OSError as error:
            print(f"I/O error [{document.name}]: {error}")
            error_data = build_error(document, error)
            error_list.append(error_data)

        except EmptyDocumentError as error:
            print(f"Empty document [{document.name}]: {error}")
            error_data = build_error(document, error)
            error_list.append(error_data)

        except UnregisteredDocumentError as error:
            print(f"Unregistered document [{document.name}]: {error}")
            error_data = build_error(document, error)
            error_list.append(error_data)

        except ValidationError as error:
            print(f"Validation error [{document.name}]: {error}")
            error_data = build_error(document, error)
            error_list.append(error_data)

        else:
            metadata_list.append(metadata)

        finally:
            print(f"Finished processing: {document.name}")

    summary = LoadingSummary(
        discovered=len(documents),
        processed=len(metadata_list),
        failed=len(error_list),
    )

    return LoadingResult(
        documents=metadata_list,
        errors=error_list,
        summary=summary,
    )


def print_summary(documents: list[Document]) -> None:
    """Display knowledge base statistics."""

    print("=== KNOWLEDGE BASE DOCUMENTS ===\n")

    for document in documents:
        print(f"ID: {document.id}")
        print(f"Filename: {document.filename}")
        print(f"Category: {document.category}")
        print(f"Characters: {document.characters}")
        print("-" * 32)

    total_documents = len(documents)
    total_characters = sum(document.characters for document in documents)

    average_characters = (
        total_characters / total_documents if total_documents > 0 else 0.0
    )

    print("\n=== KNOWLEDGE BASE SUMMARY ===\n")

    print(f"\nTotal documents: {total_documents}")
    print(f"Total characters: {total_characters}")
    print(f"Average characters per document: {average_characters:.2f}")

    if documents:
        largest_document = max(documents, key=lambda document: document.characters)

        smallest_document = min(documents, key=lambda document: document.characters)

        print("\n=== DOCUMENT STATISTICS ===\n")

        print(
            f"Largest document: {largest_document.filename} "
            f"({largest_document.characters:,} characters)"
        )

        print(
            f"Smallest document: {smallest_document.filename} "
            f"({smallest_document.characters:,} characters)"
        )


def main() -> None:
    """Run the knowledge base explorer."""

    result = load_documents(KNOWLEDGE_PATH)

    documents = result.documents
    errors = result.errors
    summary = result.summary

    print_summary(documents)

    if errors:
        print("\n=== DOCUMENT ERRORS ===\n")

        for error in errors:
            print(f"Filename: {error.filename}")
            print(f"Category: {error.category}")
            print(f"Error type: {error.error_type}")
            print(f"Message: {error.message}")
            print("-" * 32)

    print("\n=== LOADING SUMMARY ===\n")

    print(f"Discovered documents: {summary.discovered}")
    print(f"Processed documents: {summary.processed}")
    print(f"Failed documents: {summary.failed}")


if __name__ == "__main__":
    main()
