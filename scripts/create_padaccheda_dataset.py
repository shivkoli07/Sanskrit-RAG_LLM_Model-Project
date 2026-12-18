
import json
import os

# Output directory
OUTPUT_DIR = "data/processed/nlp"
OUTPUT_FILE = os.path.join(
    OUTPUT_DIR,
    "bhagavad_gita_padaccheda.json"
)

os.makedirs(OUTPUT_DIR, exist_ok=True)

# Chapter 1, Verse 1: initial Padaccheda draft
padaccheda_dataset = {
    "book": "Bhagavad Gita",
    "language": "Sanskrit",
    "dataset_type": "Padaccheda",
    "description": (
        "Separately maintained Sanskrit word-separation dataset. "
        "Entries require linguistic review before being treated as verified."
    ),
    "records": [
        {
            "chapter_number": 1,
            "verse_number": 1,

            "speaker": "धृतराष्ट्र",

            "original_joined_text": (
                "धर्मक्षेत्रे कुरुक्षेत्रे समवेता युयुत्सवः।\n"
                "मामकाः पाण्डवाश्चैव किमकुर्वत सञ्जय॥"
            ),

            "padaccheda": [
                "धर्मक्षेत्रे",
                "कुरुक्षेत्रे",
                "समवेता",
                "युयुत्सवः",
                "मामकाः",
                "पाण्डवाः",
                "च",
                "एव",
                "किम्",
                "अकुर्वत",
                "सञ्जय"
            ],

            "sandhi_separations": [
                {
                    "joined_form": "पाण्डवाश्चैव",
                    "separated_form": ["पाण्डवाः", "च", "एव"]
                },
                {
                    "joined_form": "किमकुर्वत",
                    "separated_form": ["किम्", "अकुर्वत"]
                }
            ],

            "review_status": "draft_needs_linguistic_review",
            "verified": False,

            "source": {
                "file": "data/raw/bhagavad_gita_verses.json",
                "verse_id": 1
            }
        }
    ]
}

with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
    json.dump(
        padaccheda_dataset,
        file,
        ensure_ascii=False,
        indent=4
    )

print("=" * 55)
print(" BHAGAVAD GITA PADACCHEDA DATASET")
print("=" * 55)
print("Records created:", len(padaccheda_dataset["records"]))
print("Chapter 1, Verse 1 added.")
print("Review status: Draft - needs linguistic review")
print("\nDataset saved at:")
print(os.path.abspath(OUTPUT_FILE))
print("\nPadaccheda dataset creation completed.")
