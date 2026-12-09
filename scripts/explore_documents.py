from pathlib import Path

knowledge_path = Path("knowledge")

print("=== KNOWLEDGE BASE EXPLORER ===")

print(f"Directory exists: {knowledge_path.exists()}")
print(f"Is directory: {knowledge_path.is_dir()}")

if knowledge_path.is_dir():

    documents = sorted(
        document
        for document in knowledge_path.glob("*.md")
        if document.is_file()
    )

    total_characters = 0

    print(f"Total documents: {len(documents)}")
    print("\n=== DOCUMENTS ===\n")

    for document in documents:

        content = document.read_text(encoding="utf-8")
        characters = len(content)

        print(f"Document: {document.name}")
        print(f"Total characters: {characters}")
        print("-" * 32)

        total_characters += characters

    average_characters = (
        total_characters / len(documents)
        if documents
        else 0
    )

    print("\n=== KNOWLEDGE BASE SUMMARY ===")

    print(f"Total documents: {len(documents)}")
    print(f"Total characters: {total_characters}")
    print(f"Average characters: {average_characters:.2f}")

else:
    print("Knowledge directory not found or invalid.")