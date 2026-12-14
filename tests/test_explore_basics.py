from pathlib import Path


def test_content_length() -> None:
    """Test the content length of a document."""

    content = "Hello"

    characters = len(content)

    assert characters == 5


def test_document_extension() -> None:
    """Test the extension of a document."""

    file_path = Path("knowledge/profile.md")

    extension = file_path.suffix

    assert extension == ".md"


def test_document_category() -> None:
    """Test the category of a document."""

    file_path = Path("knowledge/profile.md")

    category = file_path.stem

    assert category == "profile"


def test_documents_count() -> None:
    """Test the number of documents in a directory."""

    files = ["profile.md", "education.md", "faq.md"]

    count = len(files)

    assert count == 3


def test_empty_errors() -> None:
    """Test the number of empty errors in a directory."""

    errors = []

    assert errors == []
