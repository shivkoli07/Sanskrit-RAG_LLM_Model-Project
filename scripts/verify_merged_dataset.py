
import json
import re
from pathlib import Path
from collections import Counter, defaultdict
from datetime import datetime, timezone

# --------------------------------------------------
# FILE PATHS
# --------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    ROOT / "data" / "processed" /
    "bhagavad_gita_complete.json"
)

REPORT_FILE = (
    ROOT / "data" / "reports" /
    "merged_verification_report.json"
)

EXPECTED_CHAPTERS = 18
EXPECTED_VERSES = 701

EXPECTED_HINDI_PER_VERSE = 2
EXPECTED_ENGLISH_PER_VERSE = 5

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

def load_dataset():

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {INPUT_FILE}"
        )

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, list):
        raise ValueError("Expected a JSON array.")

    return data


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def is_empty(value):
    return value is None or (
        isinstance(value, str) and not value.strip()
    )


def add_issue(collection, message):
    collection.append(message)


# --------------------------------------------------
# MAIN VERIFICATION
# --------------------------------------------------

def verify_dataset():

    print("=" * 60)
    print(" BHAGAVAD GITA FULL DATASET VERIFICATION")
    print("=" * 60)

    data = load_dataset()

    print(f"\nLoaded records: {len(data)}")

    issues = {
        "duplicate_verse_records": [],
        "missing_fields": [],
        "missing_sanskrit_content": [],
        "missing_translations": [],
        "incorrect_translation_counts": [],
        "invalid_translation_records": [],
        "incorrect_chapter_information": [],
        "verse_marker_mismatches": [],
        "duplicate_translation_ids": [],
        "source_identifier_issues": [],
        "whitespace_warnings": []
    }

    # --------------------------------------------------
    # 1. RECORD COUNT
    # --------------------------------------------------

    if len(data) != EXPECTED_VERSES:
        add_issue(
            issues["missing_fields"],
            f"Expected {EXPECTED_VERSES} records, found {len(data)}."
        )

    # --------------------------------------------------
    # 2. EXPECTED CHAPTER / VERSE PAIRS
    # --------------------------------------------------

    expected_counts = {
        1: 47, 2: 72, 3: 43, 4: 42,
        5: 29, 6: 47, 7: 30, 8: 28,
        9: 34, 10: 42, 11: 55, 12: 20,
        13: 35, 14: 27, 15: 20, 16: 24,
        17: 28, 18: 78
    }

    expected_pairs = {
        (chapter, verse)
        for chapter, count in expected_counts.items()
        for verse in range(1, count + 1)
    }

    seen_pairs = set()
    seen_translation_ids = set()

    chapter_information = {}
    author_counts = Counter()
    language_counts = Counter()
    translation_total = 0

    # --------------------------------------------------
    # 3. INSPECT EVERY VERSE
    # --------------------------------------------------

    for index, record in enumerate(data):

        location = f"Record {index + 1}"

        if not isinstance(record, dict):
            add_issue(
                issues["missing_fields"],
                f"{location}: Record is not a JSON object."
            )
            continue

        # Required fields
        required_fields = [
            "book",
            "chapter_number",
            "verse_number",
            "global_verse_number",
            "sanskrit",
            "translations",
            "chapter_information",
            "source_identifiers"
        ]

        for field in required_fields:
            if field not in record:
                add_issue(
                    issues["missing_fields"],
                    f"{location}: Missing field '{field}'."
                )

        try:
            chapter = int(record["chapter_number"])
            verse = int(record["verse_number"])
            global_number = int(record["global_verse_number"])
        except (KeyError, TypeError, ValueError):
            add_issue(
                issues["missing_fields"],
                f"{location}: Invalid chapter or verse number."
            )
            continue

        pair = (chapter, verse)

        if pair in seen_pairs:
            add_issue(
                issues["duplicate_verse_records"],
                f"Duplicate verse: {chapter}.{verse}"
            )

        seen_pairs.add(pair)

        # Check chapter and verse numbers
        if chapter not in expected_counts:
            add_issue(
                issues["missing_fields"],
                f"{location}: Invalid chapter {chapter}."
            )
            continue

        if verse < 1 or verse > expected_counts[chapter]:
            add_issue(
                issues["missing_fields"],
                f"{location}: Invalid verse {chapter}.{verse}."
            )

        # Check global numbering
        expected_global = sum(
            count for ch, count in expected_counts.items()
            if ch < chapter
        ) + verse

        if global_number != expected_global:
            add_issue(
                issues["source_identifier_issues"],
                f"{chapter}.{verse}: Expected global number "
                f"{expected_global}, found {global_number}."
            )

        # --------------------------------------------------
        # 4. SANSKRIT CONTENT
        # --------------------------------------------------

        sanskrit = record.get("sanskrit")

        if not isinstance(sanskrit, dict):
            add_issue(
                issues["missing_sanskrit_content"],
                f"{chapter}.{verse}: Sanskrit field is invalid."
            )
            sanskrit = {}

        for field in ["text", "transliteration", "word_meanings"]:

            if is_empty(sanskrit.get(field)):
                add_issue(
                    issues["missing_sanskrit_content"],
                    f"{chapter}.{verse}: Missing Sanskrit {field}."
                )

        # Check printed chapter/verse markers
        text = sanskrit.get("text")

        if isinstance(text, str):

            markers = re.findall(
                r"।।\s*(\d+)\s*\.\s*(\d+)\s*।।",
                text
            )

            for marker_chapter, marker_verse in markers:

                marker_pair = (
                    int(marker_chapter),
                    int(marker_verse)
                )

                if marker_pair != pair:
                    add_issue(
                        issues["verse_marker_mismatches"],
                        f"{chapter}.{verse}: Text contains "
                        f"marker {marker_chapter}.{marker_verse}."
                    )

            if text != text.strip():
                add_issue(
                    issues["whitespace_warnings"],
                    f"{chapter}.{verse}: Sanskrit text has "
                    "leading or trailing whitespace."
                )

        # --------------------------------------------------
        # 5. TRANSLATION VALIDATION
        # --------------------------------------------------

        translations = record.get("translations")

        if not isinstance(translations, dict):
            add_issue(
                issues["missing_translations"],
                f"{chapter}.{verse}: Invalid translations object."
            )
            translations = {}

        hindi = translations.get("hindi", [])
        english = translations.get("english", [])

        if not isinstance(hindi, list):
            hindi = []
            add_issue(
                issues["invalid_translation_records"],
                f"{chapter}.{verse}: Hindi translations are not a list."
            )

        if not isinstance(english, list):
            english = []
            add_issue(
                issues["invalid_translation_records"],
                f"{chapter}.{verse}: English translations are not a list."
            )

        if not hindi and not english:
            add_issue(
                issues["missing_translations"],
                f"{chapter}.{verse}: No translations found."
            )

        if len(hindi) != EXPECTED_HINDI_PER_VERSE or \
           len(english) != EXPECTED_ENGLISH_PER_VERSE:

            add_issue(
                issues["incorrect_translation_counts"],
                f"{chapter}.{verse}: Found {len(hindi)} Hindi "
                f"and {len(english)} English translations."
            )

        for language, translation_list in [
            ("hindi", hindi),
            ("english", english)
        ]:

            for translation in translation_list:

                translation_total += 1

                if not isinstance(translation, dict):
                    add_issue(
                        issues["invalid_translation_records"],
                        f"{chapter}.{verse}: Invalid {language} record."
                    )
                    continue

                for field in [
                    "author",
                    "author_id",
                    "meaning",
                    "source_record_id"
                ]:

                    if field not in translation or is_empty(
                        translation.get(field)
                    ):
                        add_issue(
                            issues["invalid_translation_records"],
                            f"{chapter}.{verse}: Missing {field} "
                            f"in {language} translation."
                        )

                author = translation.get("author")

                if author:
                    author_counts[author] += 1

                language_counts[language] += 1

                record_id = translation.get("source_record_id")

                if record_id is not None:

                    if record_id in seen_translation_ids:
                        add_issue(
                            issues["duplicate_translation_ids"],
                            f"Duplicate translation ID: {record_id}"
                        )

                    seen_translation_ids.add(record_id)

                if translation.get("language") != language:
                    add_issue(
                        issues["invalid_translation_records"],
                        f"{chapter}.{verse}: Language mismatch for "
                        f"{translation.get('author')}."
                    )

        # --------------------------------------------------
        # 6. CHAPTER INFORMATION CONSISTENCY
        # --------------------------------------------------

        chapter_info = record.get("chapter_information")

        if not isinstance(chapter_info, dict):
            add_issue(
                issues["incorrect_chapter_information"],
                f"{chapter}.{verse}: Invalid chapter information."
            )
            continue

        if chapter not in chapter_information:
            chapter_information[chapter] = chapter_info

        elif chapter_information[chapter] != chapter_info:
            add_issue(
                issues["incorrect_chapter_information"],
                f"{chapter}.{verse}: Chapter information differs "
                "from other records in the same chapter."
            )

        for field in [
            "name",
            "name_meaning",
            "summary_english",
            "summary_hindi"
        ]:
            if is_empty(chapter_info.get(field)):
                add_issue(
                    issues["incorrect_chapter_information"],
                    f"Chapter {chapter}: Missing {field}."
                )

    # --------------------------------------------------
    # 7. CHECK MISSING VERSE PAIRS
    # --------------------------------------------------

    missing_pairs = sorted(expected_pairs - seen_pairs)

    for chapter, verse in missing_pairs:
        add_issue(
            issues["missing_fields"],
            f"Missing verse {chapter}.{verse}."
        )

    # --------------------------------------------------
    # 8. GENERATE REPORT
    # --------------------------------------------------

    total_issues = sum(len(items) for items in issues.values())

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),

        "dataset": "bhagavad_gita_complete.json",

        "summary": {
            "total_records": len(data),
            "unique_verse_pairs": len(seen_pairs),
            "expected_verse_pairs": len(expected_pairs),
            "total_translation_records": translation_total,
            "unique_translation_ids": len(seen_translation_ids),
            "authors": len(author_counts),
            "languages": dict(language_counts),
            "records_per_author": dict(author_counts),
            "total_issues": total_issues
        },

        "checks": issues,

        "status": (
            "PASSED - STRUCTURAL CHECKS"
            if total_issues == 0
            else "REVIEW REQUIRED"
        ),

        "note": (
            "Structural verification only. "
            "Semantic correctness and source accuracy "
            "require separate review."
        )
    }

    REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(REPORT_FILE, "w", encoding="utf-8") as file:
        json.dump(report, file, ensure_ascii=False, indent=4)

    # --------------------------------------------------
    # 9. PRINT RESULTS
    # --------------------------------------------------

    print("\n--- VERIFICATION SUMMARY ---")
    print(f"Total records: {len(data)}")
    print(f"Unique verse pairs: {len(seen_pairs)}")
    print(f"Expected verse pairs: {len(expected_pairs)}")
    print(f"Translation records: {translation_total}")
    print(f"Unique authors: {len(author_counts)}")
    print(f"Total issues: {total_issues}")

    print("\n--- ISSUE BREAKDOWN ---")

    for category, messages in issues.items():
        print(f"{category}: {len(messages)}")

    print("\nStatus:", report["status"])

    print("\nFull report saved at:")
    print(REPORT_FILE)

    print("\nVerification completed.")
    print("=" * 60)


if __name__ == "__main__":
    verify_dataset()
