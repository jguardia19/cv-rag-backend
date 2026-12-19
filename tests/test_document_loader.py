from pathlib import Path

import pytest
from pydantic import ValidationError
from scripts.explore_exceptions import EmptyDocumentError
from scripts.explore_oop import DocumentLoader
from scripts.explore_pydantic import Document, DocumentErrorDetail, LoadingResult


def test_discover_documents(tmp_path: Path) -> None:
    """Verify that the loader discovers Markdown documents."""

    # Arrange
    files = ["education.md", "projects.md", "profile.md", "notes.txt"]

    for file in files:
        file_path = tmp_path / file
        file_path.write_text("", encoding="utf-8")

    # Act
    loader = DocumentLoader(tmp_path)
    documents = loader.discover_documents()

    # Assert
    assert len(documents) == 3
    assert all(document.name != "notes.txt" for document in documents)
    assert all(document.suffix == ".md" for document in documents)


def test_discover_empty_directory(tmp_path: Path) -> None:
    """Verify that the loader returns an empty list for an empty directory."""

    # Arrange
    loader = DocumentLoader(tmp_path)

    # Act
    documents = loader.discover_documents()

    # Assert
    assert isinstance(documents, list)
    assert documents == []


def test_discover_nonexistent_directory(tmp_path: Path) -> None:
    """Verify that the loader returns an empty list for a nonexistent directory."""

    # Arrange
    non_existent_path = tmp_path / "nonexistent"

    # Act
    loader = DocumentLoader(non_existent_path)
    documents = loader.discover_documents()

    # Assert
    assert not non_existent_path.exists()
    assert documents == []


def test_read_valid_document(tmp_path: Path) -> None:
    """Verify that the loader reads a valid Markdown document."""

    # Arrange
    file_path = tmp_path / "profile.md"
    content = "Professional Profile"
    file_path.write_text(content, encoding="utf-8")

    loader = DocumentLoader(tmp_path)

    # Act
    document = loader.read_document(file_path)

    # Assert
    assert isinstance(document, str)
    assert document == content


def test_read_nonexistent_document(tmp_path: Path) -> None:
    """Verify that the loader raises an error for a nonexistent document."""

    # Arrange
    file_path = tmp_path / "nonexistent.md"

    loader = DocumentLoader(tmp_path)

    # Act & Assert
    with pytest.raises(
        FileNotFoundError,
        match="Document not found or invalid",
    ):
        loader.read_document(file_path)


def test_read_empty_document(tmp_path: Path) -> None:
    """Verify that the loader raises an error for an empty document."""
    # Arrange
    file_path = tmp_path / "empty.md"
    file_path.write_text("", encoding="utf-8")

    loader = DocumentLoader(tmp_path)

    # Act & Assert
    with pytest.raises(
        EmptyDocumentError,
        match="Document is empty",
    ):
        loader.read_document(file_path)


def test_read_invalid_encoding(tmp_path: Path) -> None:
    """Verify that the loader raises an error for invalid UTF-8 encoding."""

    # Arrange
    file_path = tmp_path / "invalid.md"
    file_path.write_bytes(b"\xff\xfe\xfd")

    loader = DocumentLoader(tmp_path)

    # Act & Assert
    with pytest.raises(UnicodeDecodeError):
        loader.read_document(file_path)


def test_build_valid_metadata(tmp_path: Path) -> None:
    """Verify that the loader builds a valid document model."""

    # Arrange
    file_path = tmp_path / "profile.md"
    content = "Professional Profile"

    loader = DocumentLoader(tmp_path)

    # Act
    document = loader.build_metadata(file_path, content)

    # Assert
    assert isinstance(document, Document)
    assert document.id == "DOC-001"
    assert document.filename == "profile.md"
    assert document.category == "profile"
    assert document.language == "en"
    assert document.extension == ".md"
    assert document.characters == len(content)
    assert document.content == content


def test_build_invalid_metadata(tmp_path: Path) -> None:
    """Verify that the loader rejects invalid document metadata."""

    # Arrange
    file_path = tmp_path / "profile.md"
    content = ""

    loader = DocumentLoader(tmp_path)

    # Act & Assert
    with pytest.raises(ValidationError):
        loader.build_metadata(file_path, content)


def test_build_error(tmp_path: Path) -> None:
    """Verify that the loader builds a structured document error."""

    # Arrange
    file_path = tmp_path / "education.md"

    error = EmptyDocumentError("Document is empty")

    loader = DocumentLoader(tmp_path)

    # Act
    error_detail = loader.build_error(file_path, error)

    # Assert
    assert isinstance(error_detail, DocumentErrorDetail)
    assert error_detail.filename == "education.md"
    assert error_detail.category == "education"
    assert error_detail.error_type == "EmptyDocumentError"
    assert error_detail.message == "Document is empty"


def test_load_valid_documents(tmp_path: Path) -> None:
    """Verify that the loader processes all valid documents."""

    # Arrange

    files = {
        "profile.md": "Professional Profile",
        "education.md": "Academic Background",
        "projects.md": "Professional Projects",
    }

    for filename, content in files.items():
        file_path = tmp_path / filename
        file_path.write_text(content, encoding="utf-8")

    loader = DocumentLoader(tmp_path)

    # Act
    result = loader.load_documents()

    # Assert
    assert isinstance(result, LoadingResult)
    assert len(result.documents) == len(files)
    assert all(isinstance(document, Document) for document in result.documents)
    assert len(result.errors) == 0
    assert result.summary.discovered == len(files)
    assert result.summary.processed == len(files)
    assert result.summary.failed == 0


def test_load_mixed_documents(tmp_path: Path) -> None:
    """Verify that the loader processes mixed documents."""

    # Arrange
    files = {
        "profile.md": "Professional Profile",
        "education.md": "",
        "projects.md": "Professional Projects",
        "faq.md": "",
        "notes.md": "Personal Notes",
    }

    for filename, content in files.items():
        file_path = tmp_path / filename

        if filename == "faq.md":
            file_path.write_bytes(b"\xff\xfe\xfd")
        else:
            file_path.write_text(content, encoding="utf-8")

    loader = DocumentLoader(tmp_path)

    # Act
    result = loader.load_documents()

    # Assert
    assert isinstance(result, LoadingResult)
    assert result.summary.discovered == 5
    assert result.summary.processed == 2
    assert result.summary.failed == 3
    assert len(result.documents) == 2
    assert len(result.errors) == 3
    assert all(isinstance(document, Document) for document in result.documents)
    assert all(isinstance(error, DocumentErrorDetail) for error in result.errors)
    processed_names = {document.filename for document in result.documents}
    assert processed_names == {"profile.md", "projects.md"}

    error_types = {error.error_type for error in result.errors}
    assert error_types == {
        "EmptyDocumentError",
        "UnicodeDecodeError",
        "UnregisteredDocumentError",
    }


def test_load_empty_directory(tmp_path: Path) -> None:
    """Verify that the loader handles an empty directory."""

    # Arrange
    loader = DocumentLoader(tmp_path)

    # Act
    result = loader.load_documents()

    # Assert
    assert isinstance(result, LoadingResult)
    assert len(result.documents) == 0
    assert len(result.errors) == 0
    assert result.summary.discovered == 0
    assert result.summary.processed == 0
    assert result.summary.failed == 0


def test_load_nonexistent_directory(tmp_path: Path) -> None:
    """Verify that the loader handles a nonexistent directory."""

    # Arrange
    non_existent_path = tmp_path / "nonexistent"

    # Act
    loader = DocumentLoader(non_existent_path)
    result = loader.load_documents()

    # Assert
    assert not non_existent_path.exists()
    assert isinstance(result, LoadingResult)
    assert len(result.documents) == 0
    assert len(result.errors) == 0
    assert result.summary.discovered == 0
    assert result.summary.processed == 0
    assert result.summary.failed == 0


def test_load_all_invalid_documents(tmp_path: Path) -> None:
    """Verify that the loader handles all invalid documents."""

    # Arrange
    files = {
        "education.md": "",
        "faq.md": "",
        "notes.md": "Personal Notes",
    }

    for filename, content in files.items():
        file_path = tmp_path / filename
        if filename == "faq.md":
            file_path.write_bytes(b"\xff\xfe\xfd")
        else:
            file_path.write_text(content, encoding="utf-8")

    loader = DocumentLoader(tmp_path)

    # Act
    result = loader.load_documents()

    # Assert
    assert isinstance(result, LoadingResult)
    assert len(result.documents) == 0
    assert len(result.errors) == 3
    assert all(isinstance(error, DocumentErrorDetail) for error in result.errors)
    assert result.summary.discovered == len(files)
    assert result.summary.processed == 0
    assert result.summary.failed == len(files)

    document_errors = {error.filename: error.error_type for error in result.errors}

    assert document_errors == {
        "education.md": "EmptyDocumentError",
        "faq.md": "UnicodeDecodeError",
        "notes.md": "UnregisteredDocumentError",
    }
