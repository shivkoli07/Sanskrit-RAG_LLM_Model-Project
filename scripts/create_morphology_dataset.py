
import json
import os

INPUT_FILE = (
    "data/processed/nlp/bhagavad_gita_padaccheda.json"
)

OUTPUT_FILE = (
    "data/processed/nlp/bhagavad_gita_morphology.json"
)

with open(INPUT_FILE, "r", encoding="utf-8") as file:
    padaccheda_data = json.load(file)

morphology_records = []

for verse in padaccheda_data["records"]:

    for word in verse["padaccheda"]:

        morphology_records.append({
            "word": word,

            "book": verse["book"] if "book" in verse else "Bhagavad Gita",
            "chapter_number": verse["chapter_number"],
            "verse_number": verse["verse_number"],

            "morphological_analysis": {
                "lemma": None,
                "part_of_speech": None,
                "gender": None,
                "number": None,
                "case": None,
                "person": None,
                "tense_mood": None,
                "verb_root": None,
                "grammatical_form": None
            },

            "analysis_status": "pending",
            "verified": False
        })

output_data = {
    "dataset_name": "Bhagavad Gita Sanskrit Morphology",
    "description": (
        "Morphological annotation review dataset "
        "for Sanskrit words from Bhagavad Gita."
    ),
    "total_words": len(morphology_records),
    "records": morphology_records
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
print(" BHAGAVAD GITA MORPHOLOGY DATASET")
print("=" * 55)

print("Total words:", len(morphology_records))
print("Analyses completed: 0")
print("Pending review:", len(morphology_records))

print("\nDataset saved at:")
print(os.path.abspath(OUTPUT_FILE))

print("\nMorphology dataset creation completed.")
