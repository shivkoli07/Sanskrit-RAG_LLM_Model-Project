
import json
from pathlib import Path

from sanskrit_parser import Parser
from indic_transliteration import sanscript


# --------------------------------------------------
# PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "nlp"
    / "bhagavad_gita_nlp.json"
)

OUTPUT_DIR = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "nlp"
)

OUTPUT_FILE = OUTPUT_DIR / "bhagavad_gita_sandhi_sample.json"


# --------------------------------------------------
# SETTINGS
# --------------------------------------------------

MAX_RECORDS = 1
MAX_CANDIDATES = 5


# --------------------------------------------------
# INITIALIZE PARSER
# --------------------------------------------------

parser = Parser(
    output_encoding="SLP1",
    score=False
)


# --------------------------------------------------
# CONVERSION
# --------------------------------------------------

def slp1_to_devanagari(word):

    return sanscript.transliterate(
        word,
        sanscript.SLP1,
        sanscript.DEVANAGARI
    )


# --------------------------------------------------
# SANDHI PROCESSING
# --------------------------------------------------

def process_token(token):

    candidates = []

    try:

        results = parser.split(
            token,
            limit=MAX_CANDIDATES
        )

        for result in results:

            # Extract individual Sanskrit components
            parts = [
                str(part)
                for part in result.split
            ]

            # Ignore unchanged, single-part results
            if len(parts) < 2:
                continue

            # Convert SLP1 components to Devanagari
            devanagari_parts = [
                slp1_to_devanagari(part)
                for part in parts
            ]

            candidate = {
    "slp1": parts,
    "devanagari": devanagari_parts,
    "review_status": "unverified"
}

            if candidate not in candidates:
                candidates.append(candidate)

            if len(candidates) >= MAX_CANDIDATES:
                break

    except Exception as error:

        return {
            "original_token": token,
            "status": "error",
            "candidates": [],
            "error": str(error)
        }

    return {
        "original_token": token,
        "status": (
            "candidates_found"
            if candidates
            else "no_multiword_split_found"
        ),
        "candidates": candidates
    }


# --------------------------------------------------
# PROCESS ONE VERSE
# --------------------------------------------------

def process_verse(record):

    nlp = record.get("sanskrit_nlp", {})

    tokens = nlp.get("tokens", [])

    processed_tokens = []

    for token in tokens:

        processed_tokens.append(
            process_token(token)
        )

    return {
        "book": record.get("book"),

        "chapter_number": record.get("chapter_number"),

        "verse_number": record.get("verse_number"),

        "speaker": nlp.get("speaker"),

        "original_text": nlp.get("original_text"),

        "verse_body": nlp.get("verse_body"),

        "tokens": tokens,

        "sandhi_analysis": processed_tokens

        
    }

    return {
    "original_token": token,
    "status": (
        "candidates_found"
        if candidates
        else "no_multiword_split_found"
    ),
    "analysis_method": "sanskrit_parser",
    "candidates": candidates,
    "selected_candidate": None,
    "verified": False
}



# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():

    print("=" * 55)
    print(" SANSKRIT SANDHI PROCESSING")
    print("=" * 55)

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Input dataset not found: {INPUT_FILE}"
        )

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        records = json.load(file)

    print(f"\nAvailable records: {len(records)}")

    sample_records = records[:MAX_RECORDS]

    processed_records = [
        process_verse(record)
        for record in sample_records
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

    print("\nSandhi analysis for first verse:")

    print(
        json.dumps(
            processed_records[0]["sandhi_analysis"],
            ensure_ascii=False,
            indent=4
        )
    )

    print("\nOutput saved at:")
    print(OUTPUT_FILE)

    print("\nSandhi sample processing completed.")


if __name__ == "__main__":
    main()
