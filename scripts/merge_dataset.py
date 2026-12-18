
import json
from pathlib import Path
from collections import defaultdict
from datetime import datetime, timezone

# --------------------------------------------------
# PATHS
# --------------------------------------------------

ROOT_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = ROOT_DIR / "data" / "raw"
PROCESSED_DIR = ROOT_DIR / "data" / "processed"
REPORTS_DIR = ROOT_DIR / "data" / "reports"

VERSE_FILE = RAW_DIR / "bhagavad_gita_verses.json"
TRANSLATION_FILE = RAW_DIR / "bhagavad_gita_translations.json"
CHAPTER_FILE = RAW_DIR / "bhagavad_gita_chapters.json"

OUTPUT_FILE = PROCESSED_DIR / "bhagavad_gita_complete.json"
REPORT_FILE = REPORTS_DIR / "merge_report.json"


# --------------------------------------------------
# LOAD JSON
# --------------------------------------------------

def load_json(file_path):
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def save_json(file_path, data):
    file_path.parent.mkdir(parents=True, exist_ok=True)

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)


# --------------------------------------------------
# MAIN MERGING PROCESS
# --------------------------------------------------

def main():

    print("=" * 55)
    print(" BHAGAVAD GITA DATASET MERGING")
    print("=" * 55)

    verses = load_json(VERSE_FILE)
    translations = load_json(TRANSLATION_FILE)
    chapters = load_json(CHAPTER_FILE)

    if not all(isinstance(data, list) for data in
               [verses, translations, chapters]):
        raise ValueError("All three JSON files must contain arrays.")

    print("\nAll three datasets loaded successfully.")

    # --------------------------------------------------
    # CHAPTER LOOKUP
    # --------------------------------------------------

    chapter_lookup = {}

    for chapter in chapters:
        chapter_number = int(chapter["chapter_number"])

        if chapter_number in chapter_lookup:
            raise ValueError(
                f"Duplicate chapter number: {chapter_number}"
            )

        chapter_lookup[chapter_number] = chapter

    if set(chapter_lookup) != set(range(1, 19)):
        raise ValueError("Expected exactly 18 chapters.")

    # --------------------------------------------------
    # BUILD GLOBAL VERSE NUMBER MAPPING
    # --------------------------------------------------

    global_to_local = {}
    expected_global_number = 1

    for chapter_number in range(1, 19):

        chapter = chapter_lookup[chapter_number]
        expected_count = int(chapter["verses_count"])

        for local_number in range(1, expected_count + 1):

            global_to_local[expected_global_number] = (
                chapter_number,
                local_number
            )

            expected_global_number += 1

    expected_total = expected_global_number - 1

    # --------------------------------------------------
    # INDEX SANSKRIT VERSES
    # --------------------------------------------------

    verse_lookup = {}

    for verse in verses:

        chapter_number = int(verse["chapter_number"])
        verse_number = int(verse["verse_number"])

        key = (chapter_number, verse_number)

        if key in verse_lookup:
            raise ValueError(f"Duplicate Sanskrit verse: {key}")

        if chapter_number not in chapter_lookup:
            raise ValueError(f"Unknown chapter: {chapter_number}")

        verse_lookup[key] = verse

    # Check every expected chapter/verse pair exists.
    expected_pairs = {
        pair for pair in global_to_local.values()
    }

    actual_pairs = set(verse_lookup.keys())

    missing_pairs = expected_pairs - actual_pairs
    unexpected_pairs = actual_pairs - expected_pairs

    if missing_pairs or unexpected_pairs:
        raise ValueError(
            f"Verse mapping problem. "
            f"Missing: {sorted(missing_pairs)}; "
            f"Unexpected: {sorted(unexpected_pairs)}"
        )

    # --------------------------------------------------
    # GROUP TRANSLATIONS BY GLOBAL VERSE NUMBER
    # --------------------------------------------------

    translation_lookup = defaultdict(list)

    for translation in translations:

        global_id = int(translation["verse_id"])
        verse_number_id = int(translation["verseNumber"])

        if global_id != verse_number_id:
            raise ValueError(
                f"Conflicting translation identifiers: "
                f"{global_id}, {verse_number_id}"
            )

        if global_id not in global_to_local:
            raise ValueError(
                f"Invalid global translation verse ID: {global_id}"
            )

        language = translation["lang"].lower()

        if language not in ("hindi", "english"):
            raise ValueError(
                f"Unexpected translation language: {language}"
            )

        translation_lookup[global_id].append({
            "author": translation["authorName"],
            "author_id": translation["author_id"],
            "language": language,
            "language_id": translation["language_id"],
            "meaning": translation["description"],
            "source_record_id": translation["id"]
        })

    # --------------------------------------------------
    # CREATE UNIFIED DATASET
    # --------------------------------------------------

    complete_dataset = []
    missing_translation_verses = []

    for global_number in range(1, expected_total + 1):

        chapter_number, local_number = global_to_local[global_number]

        original_verse = verse_lookup[
            (chapter_number, local_number)
        ]

        chapter = chapter_lookup[chapter_number]

        grouped_translations = translation_lookup.get(
            global_number, []
        )

        hindi_translations = [
            item for item in grouped_translations
            if item["language"] == "hindi"
        ]

        english_translations = [
            item for item in grouped_translations
            if item["language"] == "english"
        ]

        if not grouped_translations:
            missing_translation_verses.append(global_number)

        record = {
            "book": "Bhagavad Gita",

            "chapter_number": chapter_number,
            "verse_number": local_number,
            "global_verse_number": global_number,

            "sanskrit": {
                "text": original_verse.get("text"),
                "transliteration": original_verse.get("transliteration"),
                "word_meanings": original_verse.get("word_meanings")
            },

            "translations": {
                "hindi": hindi_translations,
                "english": english_translations
            },

            "chapter_information": {
                "name": chapter.get("name"),
                "name_meaning": chapter.get("name_meaning"),
                "name_translation": chapter.get("name_translation"),
                "name_transliterated": chapter.get("name_transliterated"),
                "summary_english": chapter.get("chapter_summary"),
                "summary_hindi": chapter.get("chapter_summary_hindi")
            },

            "source_identifiers": {
                "sanskrit_record_id": original_verse.get("id"),
                "external_id": original_verse.get("externalId"),
                "verse_order": original_verse.get("verse_order")
            },

            "verified": False
        }

        complete_dataset.append(record)

    # --------------------------------------------------
    # GENERATE MERGE REPORT
    # --------------------------------------------------

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),

        "source_totals": {
            "sanskrit_verses": len(verses),
            "translation_records": len(translations),
            "chapters": len(chapters)
        },

        "output_totals": {
            "merged_verse_records": len(complete_dataset),
            "missing_translation_verses": len(
                missing_translation_verses
            )
        },

        "translation_mapping": {
            "method": "Global verse number mapped using cumulative chapter verse counts",
            "verified_identifier_equality": True
        },

        "missing_translation_global_ids": missing_translation_verses,

        "status": (
            "MERGED - REQUIRES CONTENT VERIFICATION"
        )
    }

    # --------------------------------------------------
    # SAVE OUTPUTS
    # --------------------------------------------------

    save_json(OUTPUT_FILE, complete_dataset)
    save_json(REPORT_FILE, report)

    print("\n--- MERGE SUMMARY ---")
    print(f"Sanskrit verses: {len(verses)}")
    print(f"Translation records: {len(translations)}")
    print(f"Chapters: {len(chapters)}")
    print(f"Merged records: {len(complete_dataset)}")
    print(
        "Verses without translations:",
        len(missing_translation_verses)
    )

    print("\nComplete dataset saved at:")
    print(OUTPUT_FILE)

    print("\nMerge report saved at:")
    print(REPORT_FILE)

    print("\nMerging completed.")
    print("Content verification is still required.")

    print("=" * 55)


if __name__ == "__main__":
    main()
