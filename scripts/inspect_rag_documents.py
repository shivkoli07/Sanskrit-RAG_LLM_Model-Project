
import json

FILE = "data/processed/rag/bhagavad_gita_rag_documents.json"

with open(FILE, "r", encoding="utf-8") as file:
    data = json.load(file)

print("=" * 55)
print(" RAG DOCUMENT STRUCTURE INSPECTION")
print("=" * 55)

print("Total documents:", len(data["documents"]))

# Inspect first document
document = data["documents"][0]
metadata = document.get("metadata", {})

print("\nDOCUMENT KEYS:")
print(list(document.keys()))

print("\nMETADATA KEYS:")
print(list(metadata.keys()))

print("\nTRANSLATION FIELDS:")

for field in ["hindi_translations", "english_translations"]:
    value = metadata.get(field)

    print(f"\n{field}:")
    print("Type:", type(value).__name__)
    print("Count:", len(value) if isinstance(value, list) else "Not a list")

    if value:
        print("First item:")
        print(json.dumps(
            value[0] if isinstance(value, list) else value,
            ensure_ascii=False,
            indent=4
        ))

print("\nORIGINAL SOURCE TRANSLATION STRUCTURE:")

with open(
    "data/processed/bhagavad_gita_complete.json",
    "r",
    encoding="utf-8"
) as file:
    source = json.load(file)

print(json.dumps(
    source[0].get("translations", {}),
    ensure_ascii=False,
    indent=4
))

print("\nInspection completed.")
