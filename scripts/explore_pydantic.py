from pydantic import BaseModel, Field, field_validator, model_validator
from typing import Self


class Document(BaseModel):
    id: str = Field(min_length=1, max_length=20)
    filename: str = Field(min_length=1, max_length=255)
    category: str = Field(min_length=1, max_length=50)
    language: str = "en"
    extension: str = ".md"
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
            raise ValueError("Extension must be either .md")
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


content = "Full Stack Developer specialized in Vue.js"

document = Document(
    id="DOC-001",
    filename="profile.md",
    category="profile",
    characters=len(content),
    content=content,
)

print(document)
print(document.language)
print(document.extension)
