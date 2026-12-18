
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    ROOT / "data" / "processed" /
    "bhagavad_gita_complete.json"
)

OUTPUT_DIR = ROOT / "data" / "processed" / "preprocessing"

OUTPUT_FILE = OUTPUT_DIR / "bhagavad_gita_preprocessed.json"


def normalize_text(text):
    """
    Normalize Unicode and whitespace.
    Preserve the original text separately.
    """

    if not isinstance(text, str):
        return ""

    # Standardize Unicode representation
    text = unicodedata.normalize("NFC", text)

    # Normalize line breaks and repeated whitespace
    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n+", "\n", text)

    return text.strip()


def process_dataset():

    print("=" * 55)
    print(" BHAGAVAD GITA DATA PREPROCESSING")
    print("=" * 55)

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        records = json.load(file)

    processed_records = []

    for record in records:

        sanskrit = record.get("sanskrit", {})
        translations = record.get("translations", {})

        processed_translations = {
            "hindi": [],
            "english": []
        }

        for language in ["hindi", "english"]:

            for translation in translations.get(language, []):

                processed_translations[language].append({
                    "author": translation.get("author"),
                    "author_id": translation.get("author_id"),
                    "language": language,

                    "original_meaning": translation.get("meaning"),

                    "clean_meaning": normalize_text(
                        translation.get("meaning", "")
                    ),

                    "source_record_id": translation.get(
                        "source_record_id"
                    )
                })

        processed_record = {

            "book": record.get("book"),

            "chapter_number": record.get("chapter_number"),
            "verse_number": record.get("verse_number"),
            "global_verse_number": record.get(
                "global_verse_number"
            ),

            "sanskrit": {

                "original_text": sanskrit.get("text"),

                "clean_text": normalize_text(
                    sanskrit.get("text", "")
                ),

                "original_transliteration": sanskrit.get(
                    "transliteration"
                ),

                "clean_transliteration": normalize_text(
                    sanskrit.get("transliteration", "")
                ),

                "original_word_meanings": sanskrit.get(
                    "word_meanings"
                ),

                "clean_word_meanings": normalize_text(
                    sanskrit.get("word_meanings", "")
                )
            },

            "translations": processed_translations,

            "chapter_information": record.get(
                "chapter_information"
            ),

            "source_identifiers": record.get(
                "source_identifiers"
            )
        }

        processed_records.append(processed_record)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(
            processed_records,
            file,
            ensure_ascii=False,
            indent=4
        )

    print("\n--- PREPROCESSING SUMMARY ---")
    print("Original records:", len(records))
    print("Processed records:", len(processed_records))
    print("Original dataset preserved: YES")

    print("\nProcessed dataset saved at:")
    print(OUTPUT_FILE)

    print("\nPreprocessing completed successfully.")


if __name__ == "__main__":
    process_dataset()
