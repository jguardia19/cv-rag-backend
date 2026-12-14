from pathlib import Path
from typing import Self

from pydantic import (
    BaseModel, 
    Field,
    ValidationError,
    field_validator,
    model_validator,
)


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


class DocumentErrorDetail(BaseModel):
    """Represent a document processing error."""

    filename: str = Field(min_length=1, max_length=255)
    category: str = Field(min_length=1, max_length=50)
    error_type: str = Field(min_length=1, max_length=100)
    message: str = Field(min_length=1)


class LoadingSummary(BaseModel):
    """Represent documnet loading statistics."""

    discovered: int = Field(ge=0)
    processed: int = Field(ge=0)
    failed: int = Field(ge=0)

    @model_validator(mode="after")
    def validate_summary(self) -> Self:
        """Validate the loading summary."""
        processed_failed = self.processed + self.failed

        if self.discovered != processed_failed:
            raise ValueError("Discovered must match processed and failed")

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
            raise ValueError(
                "Documents must match processed count"
            )

        if len(self.errors) != self.summary.failed:
            raise ValueError(
                "Errors must match failed count"
            )

        return self


def build_error(
    file_path: Path,
    error: Exception,
) -> DocumentErrorDetail:
    """Build a structured document error."""

    return DocumentErrorDetail(
        filename=file_path.name,
        category=file_path.stem,
        error_type=type(error).__name__,
        message=str(error),
    )



#json_doc = Path("loading_result.json")
#json_content = json_doc.read_text(encoding="utf-8")

#restored_from_json = LoadingResult.model_validate_json(json_content)

#print(type(restored_from_json))
#print(restored_from_json.documents[0].filename)
#print(restored_from_json.errors[0].error_type)
#print(restored_from_json.summary.processed)
#print(restored_from_json == result)







#result_json = result.model_dump_json(indent=4)

#result_dict = result.model_dump()

#restored_result = LoadingResult.model_validate(result_dict)


#print(restored_result)
#print(type(restored_result))

#print(result_dict)
#print(type(result_dict))
#print(result_dict["documents"][0]["filename"])
#print(result_dict["errors"][0]["error_type"])
#print(result_dict["summary"]["processed"])

#Path("loading_result.json").write_text(result_json, encoding="utf-8")

#print(result_json)
#print(type(result_json))



def main() -> None:

    """Run Pydantic exploration exercises."""

    document = Document(
        id="DOC-001",
        filename="profile.md",
        category="profile",
        characters=5,
        content="Hello",
    )

    error = DocumentErrorDetail(
        filename="education.md",
        category="education",
        error_type="EmptyDocumentError",
        message="Document is empty",
    )

    summary = LoadingSummary(
        discovered=2,
        processed=1,
        failed=1,
    )

    result = LoadingResult(
        documents=[document],
        errors=[error],
        summary=summary,
    )

    
    try:
        document = Document(
            id="DOC-001",
            filename="profile.md",
            category="profile",
            language="fr",
            extension=".pdf",
            characters=-5,
            content="Hello",
        )

        print(document)

    except ValidationError as error:
        print("Document validation failed")
        for detail in error.errors():
            print(detail["loc"])
            print(detail["msg"])
            print("-" * 32)

    print("Application continues")


if __name__ == "__main__":
    main()
