
import json
from pathlib import Path
from collections import Counter

# Update this filename if your actual filename is different
DATASET_PATH = Path("C:\\Users\\SHIV\\OneDrive\\Apps\\Desktop\\Sanskrit-RAG-Project\\frontend\\data\\Valmiki_Ramayan_Shlokas.json")

REQUIRED_FIELDS = [
    "kanda",
    "sarga",
    "shloka",
    "shloka_text",
    "transliteration",
    "translation",
    "explanation",
    "comments"
]

def main():
    print("\n========== RAMAYANA DATASET VERIFICATION ==========\n")

    if not DATASET_PATH.exists():
        print(f"Dataset not found: {DATASET_PATH}")
        print("Please check the filename and path.")
        return

    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, list):
        print("ERROR: Dataset should contain a JSON list.")
        return

    print("Total records:", len(data))

    if not data:
        print("Dataset is empty.")
        return

    missing_fields = Counter()
    empty_fields = Counter()
    duplicate_keys = Counter()

    for index, record in enumerate(data):
        if not isinstance(record, dict):
            print(f"Invalid record at index {index}")
            continue

        for field in REQUIRED_FIELDS:
            if field not in record:
                missing_fields[field] += 1
            elif record[field] is None or (
                isinstance(record[field], str)
                and not record[field].strip()
            ):
                empty_fields[field] += 1

        key = (
            record.get("kanda"),
            record.get("sarga"),
            record.get("shloka")
        )
        duplicate_keys[key] += 1

    duplicates = {
        key: count
        for key, count in duplicate_keys.items()
        if count > 1
    }

    print("\n--- FIELD VERIFICATION ---")

    for field in REQUIRED_FIELDS:
        print(
            f"{field}: "
            f"missing={missing_fields[field]}, "
            f"empty/null={empty_fields[field]}"
        )

    print("\n--- DUPLICATE VERIFICATION ---")
    print("Duplicate verse references:", len(duplicates))

    print("\n--- KANDA VERIFICATION ---")
    kanda_counts = Counter(
        record.get("kanda")
        for record in data
        if isinstance(record, dict)
    )

    for kanda, count in kanda_counts.items():
        print(f"{kanda}: {count} verses")

    print("\n--- SAMPLE RECORD ---")
    print(json.dumps(data[0], ensure_ascii=False, indent=4))

    print("\n========== VERIFICATION COMPLETED ==========\n")


if __name__ == "__main__":
    main()
