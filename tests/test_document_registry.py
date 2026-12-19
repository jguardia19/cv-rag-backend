import pytest

from app.core.exceptions import UnregisteredDocumentError
from app.rag.document_registry import (
    DOCUMENT_IDS,
    get_document_id,
    is_registered_document,
)


def test_registered_document() -> None:
    """Verify that a registered document category is recognized."""

    # Arrange
    category = "profile"

    # Act
    result = is_registered_document(category)

    # Assert
    assert result is True


def test_unregistered_document() -> None:
    """Verify that an unregistered document category is rejected."""

    # Arrange
    category = "notes"

    # Act
    result = is_registered_document(category)

    # Arrange
    assert result is False


def test_get_valid_document_id() -> None:
    """Verify that a valid document category returns a valid identifier."""
    # Arrange
    category = "profile"

    # Act
    result = get_document_id(category)

    # Assert
    assert result == "DOC-001"


def test_get_invalid_document_id() -> None:
    """Verify that an invalid document category raises an error."""
    # Arrange
    category = "notes"

    # Act & Assert
    with pytest.raises(
        UnregisteredDocumentError,
        match=f"Document category '{category}' is not registered.",
    ):
        get_document_id(category)


def test_empty_category() -> None:
    """Verify that an empty document category is rejected."""
    # Arrange
    category = ""

    # Act & Assert
    result = is_registered_document(category)
    assert result is False
    with pytest.raises(
        UnregisteredDocumentError,
        match="Document category '' is not registered.",
    ):
        get_document_id(category)


def test_case_sensitive_category() -> None:
    """Verify that document categories are case-sensitive."""

    # Arrange
    valid_category = "profile"
    invalid_categories = ["Profile", "PROFILE"]

    # Act
    assert is_registered_document(valid_category) is True
    assert get_document_id(valid_category) == "DOC-001"

    # Act & Assert
    for category in invalid_categories:
        assert is_registered_document(category) is False
        with pytest.raises(
            UnregisteredDocumentError,
            match=f"Document category '{category}' is not registered.",
        ):
            get_document_id(category)


def test_document_ids_count() -> None:
    """Verify that the registry contains the expected number of documents."""
    # Arrange
    expected_count = 7

    # Act
    actual_count = len(DOCUMENT_IDS)

    # Assert
    assert actual_count == expected_count


def test_document_ids_are_unique() -> None:
    """Verify that all registered document identifiers are unique."""

    # Arrange
    ids = list(DOCUMENT_IDS.values())

    # Act
    duplicate_ids = {document_id for document_id in ids if ids.count(document_id) > 1}

    # Assert
    assert len(duplicate_ids) == 0
