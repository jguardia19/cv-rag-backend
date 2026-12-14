from pathlib import Path

from pydantic import ValidationError
from scripts.explore_exceptions import EmptyDocumentError, UnregisteredDocumentError
from scripts.explore_pydantic import (
    Document,
    DocumentErrorDetail,
    LoadingResult,
    LoadingSummary,
)
from scripts.explore_typed_loader import DOCUMENT_IDS, print_summary


class DocumentLoader:
    """Manage the loading ok knowledge base documents."""

    def __init__(self, directory: Path) -> None:
        # TODO: Validate the directory path

        self.directory = directory

    def discover_documents(self) -> list[Path]:
        """Discover Markdown documents in a directory"""

        if not self.directory.is_dir():
            return []

        return sorted(
            document for document in self.directory.glob("*.md") if document.is_file()
        )

    def read_document(self, file_path: Path) -> str:
        """Read the content of a Markdown document"""

        if not file_path.is_file():
            raise FileNotFoundError(f"Document not found or invalid: {file_path}")

        content = file_path.read_text(encoding="utf-8")

        if not content.strip():
            raise EmptyDocumentError(f"Document is empty: {file_path.name}")

        return content

    def build_metadata(self, file_path: Path, content: str) -> Document:
        """Build a validated document  model."""

        return Document(
            id=DOCUMENT_IDS[file_path.stem],
            filename=file_path.name,
            category=file_path.stem,
            language="en",
            extension=file_path.suffix,
            characters=len(content),
            content=content,
        )

    def build_error(self, file_path: Path, error: Exception) -> DocumentErrorDetail:
        """Build a structured document error."""

        return DocumentErrorDetail(
            filename=file_path.name,
            category=file_path.stem,
            error_type=type(error).__name__,
            message=str(error),
        )

    def load_documents(self) -> LoadingResult:
        """Load and structure all registered documents."""

        documents = self.discover_documents()

        metadata_list: list[Document] = []
        error_list: list[DocumentErrorDetail] = []

        for document in documents:
            try:
                if document.stem not in DOCUMENT_IDS:
                    raise UnregisteredDocumentError(
                        f"Document is not registered: {document.name}"
                    )

                content = self.read_document(document)
                metadata = self.build_metadata(document, content)

            except FileNotFoundError as error:
                error_data = self.build_error(document, error)
                error_list.append(error_data)

            except PermissionError as error:
                error_data = self.build_error(document, error)
                error_list.append(error_data)

            except UnicodeDecodeError as error:
                error_data = self.build_error(document, error)
                error_list.append(error_data)

            except OSError as error:
                error_data = self.build_error(document, error)
                error_list.append(error_data)

            except EmptyDocumentError as error:
                error_data = self.build_error(document, error)
                error_list.append(error_data)

            except UnregisteredDocumentError as error:
                error_data = self.build_error(document, error)
                error_list.append(error_data)

            except ValidationError as error:
                error_data = self.build_error(document, error)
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


def main() -> None:
    """Run the knowledge base explorer."""

    directory = Path("knowledge")

    loader = DocumentLoader(directory)

    result = loader.load_documents()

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
