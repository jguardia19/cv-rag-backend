from pathlib import Path


def test_temporary_directory(tmp_path: Path) -> None:
    """Verify that temporary directory exists."""

    assert tmp_path.exists()
    assert tmp_path.is_dir()
    assert isinstance(tmp_path, Path)


def test_create_temporary_file(tmp_path: Path) -> None:
    """Verify that temporary file is created."""

    # Arrange
    file_path = tmp_path / "profile.md"
    content = "Hello"

    # Act
    file_path.write_text(content, encoding="utf-8")

    # Assert
    assert file_path.exists()
    assert file_path.is_file()


def test_read_temporary_file(tmp_path: Path) -> None:
    """Verify that temporary file is read."""

    # Arrange
    file_path = tmp_path / "profile.md"
    content = "Professional Profile"
    file_path.write_text(content, encoding="utf-8")

    # act
    read_content = file_path.read_text(encoding="utf-8")

    # Assert
    assert read_content == content


def test_empty_temporary_file(tmp_path: Path) -> None:
    """Verify that temporary file is empty."""

    # Arrange
    file_path = tmp_path / "education.md"
    file_path.write_text("", encoding="utf-8")

    # Act
    read_content = file_path.read_text(encoding="utf-8")

    # Assert
    assert read_content == ""
    assert file_path.exists()
    assert len(read_content) == 0


def test_multiple_temporary_documents(tmp_path: Path) -> None:
    """Verify that multiple temporary documents are created."""
    # Arrange
    files = ["education.md", "projects.md", "profile.md"]

    for file in files:
        file_path = tmp_path / file
        file_path.write_text("", encoding="utf-8")

    # Act
    documents = list(tmp_path.glob("*.md"))

    # Assert
    assert len(documents) == len(files)
