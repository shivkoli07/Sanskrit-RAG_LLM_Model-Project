
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "rag"
    / "bhagavad_gita_rag_chunks.json"
)

with open(INPUT_FILE, "r", encoding="utf-8") as file:
    data = json.load(file)

print("=" * 55)
print(" RAG CHUNKS STRUCTURE INSPECTION")
print("=" * 55)

print("Root data type:", type(data).__name__)

if isinstance(data, dict):
    print("\nTop-level keys:", list(data.keys()))

    for key, value in data.items():
        print(f"\nKey: {key}")
        print("Value type:", type(value).__name__)

        if isinstance(value, list):
            print("Number of records:", len(value))
            if value:
                print("First record:")
                print(json.dumps(
                    value[0],
                    ensure_ascii=False,
                    indent=4
                ))
        elif isinstance(value, dict):
            print("Nested keys:", list(value.keys()))

elif isinstance(data, list):
    print("\nTotal records:", len(data))

    if data:
        print("\nFirst record:")
        print(json.dumps(
            data[0],
            ensure_ascii=False,
            indent=4
        ))

print("\nInspection completed.")
