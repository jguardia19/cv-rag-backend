from typing import Self

from pydantic import (
    BaseModel,
    Field,
    field_validator,
    model_validator,
)


class Document(BaseModel):
    """Represent a validated knowledge base document."""

    id: str = Field(min_length=1, max_length=20)
    filename: str = Field(min_length=1, max_length=255)
    category: str = Field(min_length=1, max_length=50)
    language: str = Field(default="en", validate_default=True)
    extension: str = Field(default=".md", validate_default=True)
    characters: int = Field(gt=0)
    content: str = Field(min_length=1)

    # Validators
    @field_validator("content")
    @classmethod
    def validate_content(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Content cannot be empty")
        return value

    @field_validator("language")
    @classmethod
    def validate_language(cls, value: str) -> str:
        if value not in ("en", "es"):
            raise ValueError("Language must be either en or es")
        return value

    @field_validator("extension")
    @classmethod
    def validate_extension(cls, value: str) -> str:
        if value != ".md":
            raise ValueError("Extension must be .md")
        return value

    @model_validator(mode="after")
    def validate_characters(self) -> Self:
        if self.characters != len(self.content):
            raise ValueError("Characters must match content length")

        return self

    @model_validator(mode="after")
    def validate_filename(self) -> Self:
        expected_filename = f"{self.category}{self.extension}"

        if self.filename != expected_filename:
            raise ValueError("Filename must match expected filename")

        return self


class DocumentErrorDetail(BaseModel):
    """Represent a document processing error."""

    filename: str = Field(min_length=1, max_length=255)
    category: str = Field(min_length=1, max_length=50)
    error_type: str = Field(min_length=1, max_length=100)
    message: str = Field(min_length=1)


class LoadingSummary(BaseModel):
    """Represent document loading statistics."""

    discovered: int = Field(ge=0)
    processed: int = Field(ge=0)
    failed: int = Field(ge=0)

    @model_validator(mode="after")
    def validate_summary(self) -> Self:
        """Validate the loading summary."""
        processed_failed = self.processed + self.failed

        if self.discovered != processed_failed:
            raise ValueError("Discovered must equal processed plus failed")

        return self


class LoadingResult(BaseModel):
    """Represent the complete document loading result."""

    documents: list[Document]
    errors: list[DocumentErrorDetail]
    summary: LoadingSummary

    @model_validator(mode="after")
    def validate_result(self) -> Self:
        """Validate consistency between documents, errors and summary."""

        if len(self.documents) != self.summary.processed:
            raise ValueError("Documents must match processed count")
        if len(self.errors) != self.summary.failed:
            raise ValueError("Errors must match failed count")

        return self
