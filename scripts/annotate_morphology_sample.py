
import json
import os

INPUT_FILE = "data/processed/nlp/bhagavad_gita_morphology.json"

OUTPUT_FILE = "data/processed/nlp/bhagavad_gita_morphology.json"

# Initial grammatical annotations for Bhagavad Gita 1.1.
# These are manually prepared drafts requiring expert review.

annotations = {
    "धर्मक्षेत्रे": {
        "lemma": "धर्मक्षेत्र",
        "part_of_speech": "compound noun",
        "gender": "neuter",
        "number": "singular",
        "case": "locative (सप्तमी)",
        "grammatical_form": "सप्तमी एकवचन",
        "analysis_notes": "धर्म + क्षेत्र; compound analysis needs separate review."
    },

    "कुरुक्षेत्रे": {
        "lemma": "कुरुक्षेत्र",
        "part_of_speech": "proper noun",
        "gender": "neuter",
        "number": "singular",
        "case": "locative (सप्तमी)",
        "grammatical_form": "सप्तमी एकवचन",
        "analysis_notes": "Name of the sacred geographical place."
    },

    "समवेताः": {
        "lemma": "समवेत",
        "part_of_speech": "past passive participle",
        "gender": "masculine",
        "number": "plural",
        "case": "nominative (प्रथमा)",
        "grammatical_form": "प्रथमा बहुवचन",
        "analysis_notes": "Agrees with the masculine plural subject."
    },

    "युयुत्सवः": {
        "lemma": "युयुत्सु",
        "part_of_speech": "desiderative adjective",
        "gender": "masculine",
        "number": "plural",
        "case": "nominative (प्रथमा)",
        "grammatical_form": "प्रथमा बहुवचन",
        "verb_root": "युध्",
        "analysis_notes": "Describes those who desire to fight."
    },

    "मामकाः": {
        "lemma": "मामक",
        "part_of_speech": "possessive adjective",
        "gender": "masculine",
        "number": "plural",
        "case": "nominative (प्रथमा)",
        "grammatical_form": "प्रथमा बहुवचन",
        "analysis_notes": "Means my own people or my sons in this context."
    },

    "पाण्डवाः": {
        "lemma": "पाण्डव",
        "part_of_speech": "proper noun",
        "gender": "masculine",
        "number": "plural",
        "case": "nominative (प्रथमा)",
        "grammatical_form": "प्रथमा बहुवचन",
        "analysis_notes": "Refers to the Pandavas."
    },

    "च": {
        "lemma": "च",
        "part_of_speech": "indeclinable (अव्यय)",
        "gender": None,
        "number": None,
        "case": None,
        "grammatical_form": "अव्यय",
        "analysis_notes": "Conjunction meaning and."
    },

    "एव": {
        "lemma": "एव",
        "part_of_speech": "indeclinable (अव्यय)",
        "gender": None,
        "number": None,
        "case": None,
        "grammatical_form": "अव्यय",
        "analysis_notes": "Emphatic particle."
    },

    "किम्": {
        "lemma": "किम्",
        "part_of_speech": "interrogative pronoun",
        "gender": "neuter",
        "number": "singular",
        "case": "accusative (द्वितीया)",
        "grammatical_form": "द्वितीया एकवचन",
        "analysis_notes": "Interrogative object meaning what."
    },

    "अकुर्वत": {
        "lemma": "कृ",
        "part_of_speech": "verb",
        "gender": None,
        "number": "plural",
        "case": None,
        "person": "third person (प्रथम पुरुष)",
        "tense_mood": "imperfect (लङ् लकार)",
        "verb_root": "कृ",
        "grammatical_form": "लङ् लकार, आत्मनेपद, प्रथम पुरुष बहुवचन",
        "analysis_notes": "Past-tense verb meaning did."
    },

    "सञ्जय": {
        "lemma": "सञ्जय",
        "part_of_speech": "proper noun",
        "gender": "masculine",
        "number": "singular",
        "case": "vocative (सम्बोधन)",
        "grammatical_form": "सम्बोधन एकवचन",
        "analysis_notes": "Directly addresses Sanjaya."
    }
}


with open(INPUT_FILE, "r", encoding="utf-8") as file:
    data = json.load(file)

annotated_count = 0

for record in data["records"]:
    word = record["word"]

    if word in annotations:
        record["morphological_analysis"] = annotations[word]
        record["analysis_status"] = (
            "manually_annotated_pending_expert_review"
        )
        record["verified"] = False
        annotated_count += 1

data["total_words"] = len(data["records"])
data["annotated_words"] = annotated_count
data["pending_words"] = (
    len(data["records"]) - annotated_count
)

os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)

with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
    json.dump(data, file, ensure_ascii=False, indent=4)

print("=" * 55)
print(" SANSKRIT MORPHOLOGICAL ANALYSIS")
print("=" * 55)
print("Total words:", len(data["records"]))
print("Annotated words:", annotated_count)
print("Pending words:", len(data["records"]) - annotated_count)
print("Expert verification: Pending")
print("\nUpdated dataset:")
print(os.path.abspath(OUTPUT_FILE))
print("\nMorphological annotation completed.")
