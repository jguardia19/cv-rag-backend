from pathlib import Path

file_path = Path("knowledge") / "profile.md"



print(file_path)
print("Exist:", file_path.exists())
print("Is file:", file_path.is_file())
print("Name:", file_path.name)
print("Name without extension:", file_path.stem)
print("Extension:", file_path.suffix)
print("Rute absolute:", file_path.resolve())


if file_path.exists() and file_path.is_file():
    content = file_path.read_text(encoding="utf-8")

    print("Total characters:", len(content))
    print(content[:200])
else:
    print("Document not found or invalid file")