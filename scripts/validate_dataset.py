
import json
from pathlib import Path
from collections import Counter, defaultdict
from datetime import datetime

# Project directories
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
REPORT_DIR = PROJECT_ROOT / "data" / "reports"

VERSE_FILE = RAW_DIR / "bhagavad_gita_verses.json"
TRANSLATION_FILE = RAW_DIR / "bhagavad_gita_translations.json"
CHAPTER_FILE = RAW_DIR / "bhagavad_gita_chapters.json"

REPORT_FILE = REPORT_DIR / "validation_report.json"


def load_json(path):
    """Load a JSON file and return its records."""
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if isinstance(data, list):
        return data

    # Support common JSON object wrappers
    if isinstance(data, dict):
        for key in ("data", "results", "verses", "translations", "chapters"):
            if isinstance(data.get(key), list):
                return data[key]

    raise ValueError(f"Unexpected JSON structure in {path.name}")


def safe_int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def main():
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    print("\n" + "=" * 55)
    print(" BHAGAVAD GITA DATASET VALIDATION")
    print("=" * 55)

    # Load datasets
    verses = load_json(VERSE_FILE)
    translations = load_json(TRANSLATION_FILE)
    chapters = load_json(CHAPTER_FILE)

    print("\nAll three JSON files loaded successfully.")

    report = {
        "generated_at": datetime.now().isoformat(),
        "files": {
            "verses": VERSE_FILE.name,
            "translations": TRANSLATION_FILE.name,
            "chapters": CHAPTER_FILE.name
        },
        "totals": {
            "verses": len(verses),
            "translations": len(translations),
            "chapters": len(chapters)
        },
        "checks": {},
        "warnings": [],
        "translation_mapping": {}
    }

    # -------------------------------------------------
    # 1. Validate chapter metadata
    # -------------------------------------------------

    chapter_map = {}
    chapter_duplicates = []

    for chapter in chapters:
        number = safe_int(chapter.get("chapter_number"))

        if number is None:
            report["warnings"].append(
                "Chapter record has an invalid chapter_number."
            )
            continue

        if number in chapter_map:
            chapter_duplicates.append(number)

        chapter_map[number] = chapter

    expected_chapters = set(range(1, 19))
    actual_chapters = set(chapter_map.keys())

    report["checks"]["chapter_validation"] = {
        "chapters_found": len(actual_chapters),
        "missing_chapters": sorted(expected_chapters - actual_chapters),
        "unexpected_chapters": sorted(actual_chapters - expected_chapters),
        "duplicate_chapter_numbers": chapter_duplicates
    }

    # -------------------------------------------------
    # 2. Validate Sanskrit verse records
    # -------------------------------------------------

    verse_map = {}
    verse_id_map = {}
    duplicate_verses = []
    invalid_verses = []
    missing_text = []
    chapter_counts = Counter()

    for index, verse in enumerate(verses, start=1):
        chapter_no = safe_int(verse.get("chapter_number"))
        verse_no = safe_int(verse.get("verse_number"))

        if chapter_no is None or verse_no is None:
            invalid_verses.append(index)
            continue

        key = (chapter_no, verse_no)

        if key in verse_map:
            duplicate_verses.append(f"{chapter_no}.{verse_no}")
        else:
            verse_map[key] = verse

        chapter_counts[chapter_no] += 1

        if not verse.get("text") or not str(verse.get("text")).strip():
            missing_text.append(f"{chapter_no}.{verse_no}")

        verse_id = safe_int(verse.get("id"))
        if verse_id is not None:
            verse_id_map[verse_id] = key

    # Missing verses based on chapter metadata
    missing_verse_pairs = []

    for chapter_no, chapter in chapter_map.items():
        expected_count = safe_int(chapter.get("verses_count"))

        if expected_count is None:
            continue

        for verse_no in range(1, expected_count + 1):
            if (chapter_no, verse_no) not in verse_map:
                missing_verse_pairs.append(
                    f"{chapter_no}.{verse_no}"
                )

    # Build cumulative global numbering from chapter metadata
    global_to_local = {}
    local_to_global = {}
    global_number = 0

    for chapter_no in sorted(chapter_map):
        count = safe_int(chapter_map[chapter_no].get("verses_count"))

        if count is None:
            continue

        for verse_no in range(1, count + 1):
            global_number += 1
            key = (chapter_no, verse_no)
            global_to_local[global_number] = key
            local_to_global[key] = global_number

    report["checks"]["verse_validation"] = {
        "unique_chapter_verse_pairs": len(verse_map),
        "invalid_records": invalid_verses,
        "duplicate_verses": duplicate_verses,
        "missing_verse_text": missing_text,
        "missing_verses_from_chapter_counts": missing_verse_pairs,
        "verses_per_chapter": {
            str(k): v for k, v in sorted(chapter_counts.items())
        },
        "expected_total_from_chapter_metadata": global_number
    }

    # -------------------------------------------------
    # 3. Validate translation records
    # -------------------------------------------------

    language_counts = Counter()
    author_counts = Counter()
    translation_ids = []
    invalid_translations = []
    empty_descriptions = []

    for index, record in enumerate(translations, start=1):
        language = record.get("lang", "unknown")
        author = record.get("authorName", "unknown")

        language_counts[str(language)] += 1
        author_counts[str(author)] += 1

        translation_id = safe_int(record.get("id"))
        if translation_id is not None:
            translation_ids.append(translation_id)

        if safe_int(record.get("verse_id")) is None:
            invalid_translations.append(index)

        if not str(record.get("description", "")).strip():
            empty_descriptions.append(index)

    duplicate_translation_ids = [
        value for value, count in Counter(translation_ids).items()
        if count > 1
    ]

    report["checks"]["translation_validation"] = {
        "language_distribution": dict(language_counts),
        "records_per_author": dict(author_counts),
        "invalid_verse_id_records": invalid_translations,
        "empty_descriptions": empty_descriptions,
        "duplicate_translation_record_ids": duplicate_translation_ids
    }

    # -------------------------------------------------
    # 4. Examine possible translation ID mappings
    # -------------------------------------------------

    mapping_results = {}

    for field in ("verse_id", "verseNumber"):
        values = [
            safe_int(record.get(field))
            for record in translations
        ]

        valid_values = [v for v in values if v is not None]

        # Test whether values represent global verse numbers
        global_matches = sum(
            1 for value in valid_values
            if value in global_to_local
        )

        # Test whether values represent Sanskrit verse IDs
        id_matches = sum(
            1 for value in valid_values
            if value in verse_id_map
        )

        mapping_results[field] = {
            "records_with_numeric_value": len(valid_values),
            "unique_values": len(set(valid_values)),
            "minimum": min(valid_values) if valid_values else None,
            "maximum": max(valid_values) if valid_values else None,
            "matches_global_verse_numbers": global_matches,
            "matches_sanskrit_record_ids": id_matches
        }

    report["translation_mapping"] = mapping_results

    # -------------------------------------------------
    # 5. Check chapter/verse markers in descriptions
    # -------------------------------------------------

    import re

    marker_pattern = re.compile(r"।।\s*(\d+)\.(\d+)\s*।।")
    marker_count = 0
    marker_mismatches = []

    for record in translations:
        description = str(record.get("description", ""))
        match = marker_pattern.search(description)

        if not match:
            continue

        marker_count += 1
        marked_key = (int(match.group(1)), int(match.group(2)))

        # This is a diagnostic check only.
        # It does not assume either ID field is the correct mapping.
        verse_id = safe_int(record.get("verse_id"))

        if verse_id in global_to_local:
            if global_to_local[verse_id] != marked_key:
                marker_mismatches.append({
                    "translation_id": record.get("id"),
                    "verse_id": verse_id,
                    "description_marker": (
                        f"{marked_key[0]}.{marked_key[1]}"
                    ),
                    "global_id_candidate": (
                        f"{global_to_local[verse_id][0]}."
                        f"{global_to_local[verse_id][1]}"
                    )
                })

    report["checks"]["description_marker_check"] = {
        "records_with_chapter_verse_marker": marker_count,
        "possible_global_verse_id_mismatches": marker_mismatches
    }

    # -------------------------------------------------
    # 6. Overall warnings and report
    # -------------------------------------------------

    if len(verses) != len(verse_map):
        report["warnings"].append(
            "Some Sanskrit verse records may have invalid or duplicate keys."
        )

    if missing_verse_pairs:
        report["warnings"].append(
            "Some expected chapter/verse pairs are missing."
        )

    if duplicate_verses:
        report["warnings"].append(
            "Duplicate Sanskrit chapter/verse pairs were found."
        )

    if not chapters:
        report["warnings"].append(
            "Chapter metadata is empty."
        )

    if len(verses) != global_number:
        report["warnings"].append(
            "Sanskrit verse total differs from chapter metadata total."
        )

    if marker_mismatches:
        report["warnings"].append(
            "Some translation verse_id values may not match "
            "the chapter/verse markers in their descriptions."
        )

    with REPORT_FILE.open("w", encoding="utf-8") as file:
        json.dump(report, file, ensure_ascii=False, indent=4)

    # -------------------------------------------------
    # 7. Display summary
    # -------------------------------------------------

    print("\n--- DATASET SUMMARY ---")
    print("Sanskrit verses:", len(verses))
    print("Translation records:", len(translations))
    print("Chapter records:", len(chapters))
    print("Unique Sanskrit verse pairs:", len(verse_map))
    print("Expected verses from chapter metadata:", global_number)

    print("\n--- TRANSLATION LANGUAGES ---")
    for language, count in language_counts.items():
        print(f"{language}: {count}")

    print("\n--- TRANSLATION MAPPING CANDIDATES ---")
    for field, result in mapping_results.items():
        print(f"\n{field}:")
        print("  Unique values:", result["unique_values"])
        print("  Global-number matches:",
              result["matches_global_verse_numbers"])
        print("  Sanskrit-ID matches:",
              result["matches_sanskrit_record_ids"])

    print("\n--- WARNINGS ---")
    if report["warnings"]:
        for warning in report["warnings"]:
            print("WARNING:", warning)
    else:
        print("No structural warnings detected.")

    print("\nFull report saved at:")
    print(REPORT_FILE)

    print("\nValidation completed.")
    print("=" * 55)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("\nVALIDATION FAILED:", error)
        print("Check your filenames, JSON format and folder structure.")
