
import json
import os

NLP_FILE = "data/processed/nlp/bhagavad_gita_nlp.json"

PADACCHEDA_FILE = (
    "data/processed/nlp/bhagavad_gita_padaccheda.json"
)

MORPHOLOGY_FILE = (
    "data/processed/nlp/bhagavad_gita_morphology.json"
)

OUTPUT_FILE = (
    "data/processed/nlp/bhagavad_gita_nlp_integrated.json"
)


def load_json(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def get_records(data):
    """Support both JSON arrays and objects containing records."""
    if isinstance(data, list):
        return data

    if isinstance(data, dict):
        return data.get("records", [])

    return []


def get_verse_key(record):
    """Create a chapter/verse key for matching records."""
    chapter = record.get("chapter_number")
    verse = record.get("verse_number")

    if chapter is None:
        chapter = record.get("chapter_id")

    if verse is None:
        verse = record.get("verseNumber")

    if chapter is None or verse is None:
        return None

    return (int(chapter), int(verse))


# Load all three datasets
nlp_data = load_json(NLP_FILE)
padaccheda_data = load_json(PADACCHEDA_FILE)
morphology_data = load_json(MORPHOLOGY_FILE)

nlp_records = get_records(nlp_data)
padaccheda_records = get_records(padaccheda_data)
morphology_records = get_records(morphology_data)


# Index Padaccheda records by chapter and verse
padaccheda_index = {}

for record in padaccheda_records:
    key = get_verse_key(record)

    if key is not None:
        padaccheda_index[key] = record


# Index morphology records by Sanskrit word
morphology_index = {}

for record in morphology_records:
    word = record.get("word")

    if word:
        morphology_index[word] = record


integrated_records = []
unmatched_verses = 0

for nlp_record in nlp_records:

    key = get_verse_key(nlp_record)

    if key is None:
        unmatched_verses += 1
        continue

    chapter_number, verse_number = key

    padaccheda_record = padaccheda_index.get(key)

    padaccheda_words = (
        padaccheda_record.get("padaccheda", [])
        if padaccheda_record
        else []
    )

    # Attach morphology to each Padaccheda word
    word_analyses = []

    for word in padaccheda_words:
        morphology = morphology_index.get(word)

        word_analyses.append({
            "word": word,
            "morphological_analysis": (
                morphology.get("morphological_analysis")
                if morphology
                else None
            ),
            "analysis_status": (
                morphology.get("analysis_status", "pending")
                if morphology
                else "not_available"
            ),
            "verified": (
                morphology.get("verified", False)
                if morphology
                else False
            )
        })

    integrated_records.append({
        "book": "Bhagavad Gita",
        "chapter_number": chapter_number,
        "verse_number": verse_number,

        "original_nlp_data": nlp_record,

        "padaccheda": {
            "words": padaccheda_words,
            "review_status": (
                padaccheda_record.get(
                    "review_status",
                    "not_available"
                )
                if padaccheda_record
                else "not_available"
            ),
            "verified": (
                padaccheda_record.get("verified", False)
                if padaccheda_record
                else False
            )
        },

        "morphological_analysis": word_analyses,

        "integration_status": "integrated_sample"
    })


# Save integrated dataset
output_data = {
    "dataset_name": "Bhagavad Gita Integrated Sanskrit NLP Dataset",
    "description": (
        "Combines Sanskrit tokenization, Padaccheda "
        "and morphological annotations."
    ),
    "total_integrated_verses": len(integrated_records),
    "total_morphology_records": len(morphology_records),
    "unmatched_nlp_records": unmatched_verses,
    "records": integrated_records
}

os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)

with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
    json.dump(
        output_data,
        file,
        ensure_ascii=False,
        indent=4
    )

print("=" * 55)
print(" INTEGRATED SANSKRIT NLP DATASET")
print("=" * 55)

print("NLP records loaded:", len(nlp_records))
print("Padaccheda records loaded:", len(padaccheda_records))
print("Morphology records loaded:", len(morphology_records))
print("Integrated verses:", len(integrated_records))
print("Unmatched NLP records:", unmatched_verses)

print("\nDataset saved at:")
print(os.path.abspath(OUTPUT_FILE))

print("\nSanskrit NLP integration completed.")
