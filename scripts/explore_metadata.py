from pathlib import Path

knowledge_path = Path("knowledge")

document_ids = {
    "profile": "DOC-001",
    "experience": "DOC-002",
    "technical_skills": "DOC-003",
    "projects": "DOC-004",
    "education": "DOC-005",
    "certifications": "DOC-006",
    "faq": "DOC-007"
}

knowledge_documents = []

if knowledge_path.is_dir():

    documents = sorted(
        document
        for document in knowledge_path.glob("*.md")
        if document.is_file()
    )

    for document in documents:

        category = document.stem

        document_id = document_ids.get(category)

        if document_id is None:
            print(f"Warning: Unregistered document {document.name}")
            continue

        content = document.read_text(encoding="utf-8")

        document_data = {
            "id": document_id,
            "filename": document.name,
            "category": category,
            "language": "en",
            "extension": document.suffix,
            "characters": len(content),
            "content": content,
        }

        knowledge_documents.append(document_data)

        print(f"Document {document.name} processed successfully.")

    
    for document in knowledge_documents:
        print(f"Document ID: {document['id']}")
        print(f"Filename: {document['filename']}")
        print(f"Category: {document['category']}")
        print(f"Language: {document['language']}")
        print(f"Extension: {document['extension']}")
        print(f"Characters: {document['characters']}")

        print("-" * 32)
    
     # Knowledge base summary
    print("\n=== KNOWLEDGE BASE SUMMARY ===")

    print(f"Discovered documents: {len(documents)}")
    print(f"Processed documents: {len(knowledge_documents)}")
    print(f"Skipped documents: {len(documents) - len(knowledge_documents)}")


else:
    print("Knowledge directory not found.")