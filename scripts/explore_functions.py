from pathlib import Path

KNOWLEDGE_PATH = Path("knowledge")

DOCUMENT_IDS = {
    "profile": "DOC-001",
    "experience": "DOC-002",
    "technical_skills": "DOC-003",
    "projects": "DOC-004",
    "education": "DOC-005",
    "certifications": "DOC-006",
    "faq": "DOC-007",
}


def discover_documents(directory: Path) -> list[Path]:
    """Discover Markdown documents in a directory"""

    if not directory.is_dir():
        return []
    
    return sorted(
        document
        for document in directory.glob("*.md")
        if document.is_file()
    )


def read_document(file_path: Path) -> str:
    """Read the content of a Markdown document"""

    if not file_path.is_file():
        raise FileNotFoundError(
            f"Document not found or invalid: {file_path}"
        )
    
    return file_path.read_text(encoding="utf-8")


def build_metadata(file_path: Path, content: str) -> dict:
    """Build a structured document dictionary."""

    return {
        "id": DOCUMENT_IDS[file_path.stem],
        "filename": file_path.name,
        "category": file_path.stem,
        "language": "en",
        "extension": file_path.suffix,
        "characters": len(content),
        "content": content,
    }

def load_documents(directory: Path) -> list[dict]:
    """Load and structure all registered documents."""

    documents = discover_documents(directory)

    metadata_list = []

    for document in documents:

        if document.stem not in DOCUMENT_IDS:
            print(f"Warning: Unregistered document {document.name}")
            continue

        content = read_document(document)

        metadata = build_metadata(document, content)

        metadata_list.append(metadata)

    return metadata_list


documents = load_documents(KNOWLEDGE_PATH)

for document in documents:
    print(f"ID: {document['id']}")
    print(f"Filename: {document['filename']}")
    print(f"Category: {document['category']}")
    print(f"Characters: {document['characters']}")
    print("-" * 32)

print(f"Total documents: {len(documents)}")




