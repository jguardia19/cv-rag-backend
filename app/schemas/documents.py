from typing import Self

from pydantic import BaseModel, Field, field_validator, model_validator

from app.schemas.knowledge import DocumentErrorDetail


class DocumentMetadata(BaseModel):
    """Represent the metadata of a knowledge base document."""

    id: str = Field(min_length=1, max_length=20)
    filename: str = Field(min_length=1, max_length=255)
    category: str = Field(min_length=1, max_length=50)
    language: str
    extension: str
    characters: int = Field(gt=0)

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
    def validate_filename(self) -> Self:
        expected_filename = f"{self.category}{self.extension}"

        if self.filename != expected_filename:
            raise ValueError("Filename must match expected filename")

        return self


class DocumentDetail(DocumentMetadata):
    """Represent a complete knowledge base document."""

    content: str = Field(min_length=1)

    @field_validator("content")
    @classmethod
    def validate_content(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Content must not be blank")
        return value

    @model_validator(mode="after")
    def validate_content_length(self) -> Self:
        if self.characters != len(self.content):
            raise ValueError(
                f"Characters must match content length: "
                f"expected {len(self.content)}, got {self.characters}"
            )
        return self


class DocumentListResponse(BaseModel):
    """Represent a list of knowledge base documents."""

    total: int = Field(ge=0)
    documents: list[DocumentMetadata]

    @model_validator(mode="after")
    def validate_total(self) -> Self:
        if len(self.documents) != self.total:
            raise ValueError(
                f"Total must match documents count: "
                f"expected {len(self.documents)}, got {self.total}"
            )
        return self


class DocumentErrorsResponse(BaseModel):
    """Represent a list of knowledge base document errors."""

    total: int = Field(ge=0)
    errors: list[DocumentErrorDetail]

    @model_validator(mode="after")
    def validate_total(self) -> Self:
        if len(self.errors) != self.total:
            raise ValueError(
                f"Total must match errors count: "
                f"expected {len(self.errors)}, got {self.total}"
            )
        return self
