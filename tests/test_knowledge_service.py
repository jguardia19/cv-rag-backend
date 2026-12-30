from unittest.mock import Mock

import pytest

from app.rag.document_loader import DocumentLoader
from app.schemas.knowledge import (
    Document,
    DocumentErrorDetail,
    LoadingResult,
    LoadingSummary,
)
from app.services.knowledge_service import KnowledgeService


@pytest.fixture
def sample_documents() -> list[Document]:
    """Provide sample knowledge base documents."""

    profile_content = "Professional profile"
    projects_content = "Professional projects"

    profile_document = Document(
        id="DOC-001",
        filename="profile.md",
        category="profile",
        language="en",
        extension=".md",
        characters=len(profile_content),
        content=profile_content,
    )

    projects_document = Document(
        id="DOC-004",
        filename="projects.md",
        category="projects",
        language="en",
        extension=".md",
        characters=len(projects_content),
        content=projects_content,
    )

    return [profile_document, projects_document]


@pytest.fixture
def sample_loading_result(
    sample_documents: list[Document],
) -> LoadingResult:
    """Provide a sample knowledge base loading result."""

    # Create the loading summary
    summary = LoadingSummary(
        discovered=len(sample_documents),
        processed=len(sample_documents),
        failed=0,
    )

    # Create the loading errors
    errors = []

    # Create and return the LoadingResult
    return LoadingResult(
        documents=sample_documents,
        errors=errors,
        summary=summary,
    )


@pytest.fixture
def mock_loader(
    sample_loading_result: LoadingResult,
) -> Mock:
    """Provide a mocked document loader."""

    # Create the mocked DocumentLoader
    loader = Mock(spec=DocumentLoader)

    # Configure the return value of load_documents()
    loader.load_documents.return_value = sample_loading_result

    # Return the mocked loader
    return loader


@pytest.fixture
def knowledge_service(
    mock_loader: Mock,
) -> KnowledgeService:
    """Provide a knowledge service with a mocked loader."""

    # Create the KnowledgeService instance
    service = KnowledgeService(loader=mock_loader)

    # Return the service
    return service


def test_knowledge_service_initialization() -> None:
    """Test the knowledge service dependency injection."""

    loader = Mock(spec=DocumentLoader)
    service = KnowledgeService(loader=loader)

    assert service.loader is loader


def test_load_knowledge() -> None:
    """Test loading the knowledge base through the service."""

    loader = Mock(spec=DocumentLoader)

    loader.load_documents.return_value = LoadingResult(
        documents=[],
        errors=[],
        summary=LoadingSummary(discovered=0, processed=0, failed=0),
    )

    service = KnowledgeService(loader=loader)

    result = service.load_knowledge()

    assert result.documents == []
    assert result.errors == []
    assert result is loader.load_documents.return_value

    loader.load_documents.assert_called_once_with()


def test_get_documents(
    knowledge_service: KnowledgeService,
    sample_documents: list[Document],
    mock_loader: Mock,
) -> None:
    """Test retrieving knowledge base documents."""

    # Act: Retrieve the documents
    documents = knowledge_service.get_documents()

    # Assert: Validate the returned documents
    assert isinstance(documents, list)
    assert documents == sample_documents
    assert len(documents) == len(sample_documents)
    assert all(isinstance(document, Document) for document in documents)

    # Assert: Verify the interaction with the mocked loader
    mock_loader.load_documents.assert_called_once_with()


@pytest.mark.parametrize(
    "document_id, expected_filename",
    [
        ("DOC-001", "profile.md"),
        ("DOC-004", "projects.md"),
        ("DOC-999", None),
        ("DOC-002", None),
        ("", None),
        ("doc-001", None),
    ],
)
def test_get_document_by_id(
    knowledge_service: KnowledgeService,
    mock_loader: Mock,
    document_id: str,
    expected_filename: str | None,
) -> None:
    """Test retrieving a document by its registered identifier."""

    # Act: Retrieve the document by ID
    document = knowledge_service.get_document_by_id(document_id)

    # Assert: Handle the expected None scenario
    if expected_filename is None:
        assert document is None
    else:
        assert isinstance(document, Document)
        assert document.id == document_id
        assert document.filename == expected_filename

    # Assert: Verify the interaction with the mocked loader
    mock_loader.load_documents.assert_called_once_with()


@pytest.mark.parametrize(
    "category, expected_id",
    [
        ("profile", "DOC-001"),
        ("projects", "DOC-004"),
        ("notes", None),
        ("experience", None),
        ("", None),
        ("PROJECTS", None),
    ],
)
def test_get_document_by_category(
    knowledge_service: KnowledgeService,
    mock_loader: Mock,
    category: str,
    expected_id: str | None,
) -> None:
    """Test retrieving a document by its category."""

    # Act: Retrieve the document by category
    document = knowledge_service.get_document_by_category(category)

    # Assert: Handle the expected None scenario
    if expected_id is None:
        assert document is None
    else:
        assert isinstance(document, Document)
        assert document.id == expected_id
        assert document.category == category

    # Assert: Verify the interaction with the mocked loader
    mock_loader.load_documents.assert_called_once_with()


def test_get_summary(
    knowledge_service: KnowledgeService,
    sample_loading_result: LoadingResult,
    mock_loader: Mock,
) -> None:
    """Test retrieving the knowledge base loading summary."""
    # Act: Retrieve the loading summary
    summary = knowledge_service.get_summary()

    # Assert: Validate the summary type
    assert isinstance(summary, LoadingSummary)
    assert summary is sample_loading_result.summary

    # Assert: Validate the loading statistics
    assert summary.discovered == sample_loading_result.summary.discovered
    assert summary.processed == sample_loading_result.summary.processed
    assert summary.failed == sample_loading_result.summary.failed
    assert summary.discovered == summary.processed + summary.failed

    # Assert: Verify the interaction with the mocked loader
    mock_loader.load_documents.assert_called_once_with()


def test_get_errors_without_errors(
    knowledge_service: KnowledgeService,
    sample_loading_result: LoadingResult,
    mock_loader: Mock,
) -> None:
    """Test retrieving errors when all documents are valid."""

    # Act: Retrieve the loading errors
    errors = knowledge_service.get_errors()

    # Assert: Validate the result type
    assert isinstance(errors, list)
    assert errors == []

    # Assert: Validate the returned errors
    assert errors is sample_loading_result.errors

    # Assert: Validate the number of errors
    assert len(errors) == 0

    # Assert: Verify the interaction with the mocked loader
    mock_loader.load_documents.assert_called_once_with()


def test_get_errors_with_errors(
    knowledge_service: KnowledgeService,
    sample_documents: list[Document],
    mock_loader: Mock,
) -> None:
    """Test retrieving errors when document processing partially fails."""

    # Arrange: Create a DocumentErrorDetail
    error_detail = DocumentErrorDetail(
        filename="education.md",
        category="education",
        error_type="EmptyDocumentError",
        message="Document 'education.md' is empty.",
    )

    # Arrange: Create the LoadingSummary
    summary = LoadingSummary(
        discovered=len(sample_documents) + 1,
        processed=len(sample_documents),
        failed=1,
    )

    # Arrange: Create the partial LoadingResult
    result = LoadingResult(
        documents=sample_documents,
        errors=[error_detail],
        summary=summary,
    )

    # Arrange: Override the mocked loader return value
    mock_loader.load_documents.return_value = result

    # Act: Retrieve the loading errors
    errors = knowledge_service.get_errors()

    # Assert: Validate the returned errors
    assert isinstance(errors, list)
    assert errors == [error_detail]

    # Assert: Validate the returned errors
    assert errors is result.errors

    # Assert: Validate the number of errors
    assert len(errors) == 1

    # Assert: Validate the error details
    error = errors[0]
    assert isinstance(error, DocumentErrorDetail)
    assert error.filename == error_detail.filename
    assert error.category == error_detail.category
    assert error.error_type == error_detail.error_type
    assert error.message == error_detail.message

    # Assert: Verify the interaction with the mocked loader
    mock_loader.load_documents.assert_called_once_with()
