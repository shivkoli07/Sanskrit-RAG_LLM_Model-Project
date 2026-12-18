
import json
import re
import unicodedata
from pathlib import Path


# --------------------------------------------------
# PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    PROJECT_ROOT / "data" / "processed"
    / "preprocessing" / "bhagavad_gita_preprocessed.json"
)

OUTPUT_DIR = PROJECT_ROOT / "data" / "processed" / "nlp"

OUTPUT_FILE = OUTPUT_DIR / "bhagavad_gita_nlp.json"


# --------------------------------------------------
# REGULAR EXPRESSIONS
# --------------------------------------------------

VERSE_MARKER_PATTERN = re.compile(
    r"(?:॥|।।)\s*(\d+)\.(\d+)\s*(?:॥|।।)"
)

# Speaker attribution: e.g. धृतराष्ट्र उवाच
SPEAKER_PATTERN = re.compile(
    r"^\s*([^\n।॥]+?)\s+उवाच"
)

# Devanagari word-like units
DEVANAGARI_TOKEN_PATTERN = re.compile(
    r"[\u0904-\u0939\u093D\u0950-\u095F"
    r"\u0960-\u0963\u0971-\u097F]"
    r"[\u0900-\u093C\u093E-\u094F"
    r"\u0951-\u0957\u0962-\u0963\u0971-\u097F]*"
)


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def get_clean_text(data, clean_key, original_key):
    return data.get(clean_key) or data.get(original_key) or ""


def extract_verse_marker(text):

    match = VERSE_MARKER_PATTERN.search(text)

    if not match:
        return None

    return {
        "chapter_number": int(match.group(1)),
        "verse_number": int(match.group(2)),
        "original_marker": match.group(0)
    }


def extract_speaker(text):

    match = SPEAKER_PATTERN.match(text)

    if not match:
        return None, text

    speaker = match.group(1).strip()

    remaining_text = text[match.end():].strip()

    # Remove optional punctuation after उवाच
    remaining_text = re.sub(
        r"^[।॥]+\s*",
        "",
        remaining_text
    )

    return speaker, remaining_text


def extract_verse_body(text):

    return VERSE_MARKER_PATTERN.sub("", text).strip()


def tokenize_sanskrit(text):
    """
    Extract basic Devanagari tokens.
    This is whitespace-independent token extraction,
    not complete Sanskrit Padaccheda.
    """

    tokens = DEVANAGARI_TOKEN_PATTERN.findall(text)

    return tokens


# --------------------------------------------------
# PROCESS ONE VERSE
# --------------------------------------------------

def process_verse(record):

    sanskrit = record.get("sanskrit", {})

    original_text = get_clean_text(
        sanskrit, "original_text", "text"
    )

    clean_text = get_clean_text(
        sanskrit, "clean_text", "text"
    )

    clean_text = unicodedata.normalize("NFC", clean_text)

    # Extract marker from original cleaned text
    marker = extract_verse_marker(clean_text)

    # Extract speaker
    speaker, text_without_speaker = extract_speaker(clean_text)

    # Remove verse marker
    verse_body = extract_verse_body(text_without_speaker)

    # Basic tokenization
    tokens = tokenize_sanskrit(verse_body)

    # Preserve transliteration
    transliteration = get_clean_text(
        sanskrit, "clean_transliteration", "transliteration"
    )

    # Preserve word meanings
    word_meanings = get_clean_text(
        sanskrit, "clean_word_meanings", "word_meanings"
    )

    return {
        "book": record.get("book"),

        "chapter_number": record.get("chapter_number"),

        "verse_number": record.get("verse_number"),

        "global_verse_number": record.get(
            "global_verse_number"
        ),

        "sanskrit_nlp": {
            "original_text": original_text,

            "speaker": speaker,

            "verse_marker": marker,

            "verse_body": verse_body,

            "tokens": tokens,

            "token_count": len(tokens),

            "transliteration": transliteration,

            "word_meanings": word_meanings
        },

        "translations": record.get("translations", {}),

        "chapter_information": record.get(
            "chapter_information", {}
        ),

        "source_identifiers": record.get(
            "source_identifiers", {}
        )
    }


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():

    print("=" * 55)
    print(" SANSKRIT NLP PROCESSING")
    print("=" * 55)

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Input dataset not found: {INPUT_FILE}"
        )

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        records = json.load(file)

    print(f"\nInput records: {len(records)}")

    processed_records = [
        process_verse(record)
        for record in records
    ]

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(
            processed_records,
            file,
            ensure_ascii=False,
            indent=4
        )

    print(f"\nProcessed records: {len(processed_records)}")

    print("\nSample NLP output:")

    print(
        json.dumps(
            processed_records[0]["sanskrit_nlp"],
            ensure_ascii=False,
            indent=4
        )
    )

    print("\nNLP dataset saved at:")
    print(OUTPUT_FILE)

    print("\nSanskrit NLP processing completed.")


if __name__ == "__main__":
    main()
