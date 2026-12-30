
import json
import unicodedata
import re
from pathlib import Path
from collections import Counter

# Project root
BASE_DIR = Path(__file__).resolve().parents[1]

# Original dataset
INPUT_FILE = BASE_DIR / "frontend" / "data" / "Valmiki_Ramayan_Shlokas.json"

# Processed dataset output
OUTPUT_DIR = BASE_DIR / "data" / "processed" / "ramayana"
OUTPUT_FILE = OUTPUT_DIR / "ramayana_processed.json"


def clean_text(value):
    """Normalize Unicode and clean unnecessary whitespace."""

    if value is None:
        return None

    if not isinstance(value, str):
        value = str(value)

    value = unicodedata.normalize("NFC", value)
    value = value.replace("\u200b", "")

    # Normalize repeated spaces and line breaks
    value = re.sub(r"\s+", " ", value).strip()

    return value if value else None


def preprocess_record(record):
    """Prepare one Ramayana verse for RAG retrieval."""

    processed = {
        "kanda": clean_text(record["kanda"]),
        "sarga": int(record["sarga"]),
        "shloka": int(record["shloka"]),
        "shloka_text": clean_text(record["shloka_text"]),
        "transliteration": clean_text(record["transliteration"]),
        "translation": clean_text(record["translation"]),
        "explanation": clean_text(record["explanation"]),
        "comments": clean_text(record.get("comments"))
    }

    # Build searchable text from available fields
    text_parts = [
        processed["shloka_text"],
        processed["transliteration"],
        processed["translation"],
        processed["explanation"],
        processed["comments"]
    ]

    processed["retrieval_text"] = "\n".join(
        part for part in text_parts if part
    )

    # Human-readable scripture reference
    processed["reference"] = (
        f"Ramayana - {processed['kanda']} - "
        f"Sarga {processed['sarga']} - "
        f"Shloka {processed['shloka']}"
    )

    return processed


def main():

    print("\n========== RAMAYANA PREPROCESSING ==========\n")

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Original dataset not found: {INPUT_FILE}"
        )

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        raw_data = json.load(file)

    processed_data = []
    references = set()

    for index, record in enumerate(raw_data):

        try:
            processed = preprocess_record(record)

            reference_key = (
                processed["kanda"],
                processed["sarga"],
                processed["shloka"]
            )

            if reference_key in references:
                raise ValueError(
                    f"Duplicate reference: {reference_key}"
                )

            references.add(reference_key)
            processed_data.append(processed)

        except Exception as error:
            raise ValueError(
                f"Error processing record {index}: {error}"
            ) from error

    # Create output directory
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Save processed dataset
    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(
            processed_data,
            file,
            ensure_ascii=False,
            indent=2
        )

    # Kanda statistics
    kanda_counts = Counter(
        record["kanda"] for record in processed_data
    )

    print("Original records:", len(raw_data))
    print("Processed records:", len(processed_data))
    print("Unique references:", len(references))

    print("\n--- KANDA-WISE COUNTS ---")

    for kanda, count in kanda_counts.items():
        print(f"{kanda}: {count}")

    print("\n--- SAMPLE PROCESSED RECORD ---")
    print(json.dumps(
        processed_data[0],
        ensure_ascii=False,
        indent=2
    ))

    print("\nProcessed dataset saved at:")
    print(OUTPUT_FILE)

    print("\n========== PREPROCESSING COMPLETED ==========\n")


if __name__ == "__main__":
    main()
