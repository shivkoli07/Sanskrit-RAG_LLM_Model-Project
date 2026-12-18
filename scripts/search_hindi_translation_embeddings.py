
import json
import numpy as np

from pathlib import Path
from sentence_transformers import SentenceTransformer


# ============================================================
# PATHS AND SETTINGS
# ============================================================

ROOT = Path(__file__).resolve().parent.parent

EMBEDDINGS_FILE = (
    ROOT / "data" / "processed" / "embeddings"
    / "bhagavad_gita_hindi_translation_embeddings.npz"
)

METADATA_FILE = (
    ROOT / "data" / "processed" / "embeddings"
    / "bhagavad_gita_hindi_translation_metadata.json"
)

MODEL_NAME = "sentence-transformers/LaBSE"
TOP_K = 5


# ============================================================
# LOAD DATA
# ============================================================

print("=" * 65)
print(" HINDI TRANSLATION-ONLY SEMANTIC SEARCH")
print("=" * 65)

data = np.load(EMBEDDINGS_FILE)
embeddings = data["embeddings"]

with open(METADATA_FILE, "r", encoding="utf-8") as file:
    metadata = json.load(file)

if len(embeddings) != len(metadata):
    raise ValueError("Embedding and metadata counts do not match.")

print("Embeddings loaded:", embeddings.shape)
print("Metadata records:", len(metadata))


# ============================================================
# LOAD MODEL
# ============================================================

print("\nLoading LaBSE model...")

model = SentenceTransformer(MODEL_NAME)

print("Model loaded successfully.")


# ============================================================
# SEARCH FUNCTION
# ============================================================

def search_hindi(query):

    query_embedding = model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True
    )[0]

    scores = np.dot(embeddings, query_embedding)

    top_indices = np.argsort(scores)[::-1][:TOP_K]

    print("\n" + "=" * 65)
    print("QUERY:", query)
    print("=" * 65)

    for rank, index in enumerate(top_indices, start=1):

        record = metadata[index]
        details = record.get("metadata", {})

        chapter = (
            details.get("chapter_number")
            or details.get("chapter")
            or "Unknown"
        )

        verse = (
            details.get("verse_number")
            or details.get("verse")
            or "Unknown"
        )

        translator = (
            details.get("translator")
            or details.get("author")
            or "Unknown"
        )

        print(f"\nRank {rank}")
        print("Chunk ID:", record.get("chunk_id"))
        print(f"Reference: Chapter {chapter}, Verse {verse}")
        print("Translator:", translator)
        print("Similarity:", round(float(scores[index]), 4))
        print("Translation:")
        print(record.get("translation", "")[:700])


# ============================================================
# TEST QUERIES
# ============================================================

test_queries = [
    "भगवद्गीता में कर्मयोग का क्या अर्थ है?",
    "मन को कैसे नियंत्रित करना चाहिए?",
    "मनुष्य को अपने कर्मों के फल की चिंता क्यों नहीं करनी चाहिए?",
    "आत्मा का वास्तविक स्वरूप क्या है?",
    "मनुष्य परम शांति कैसे प्राप्त कर सकता है?"
]

for query in test_queries:
    search_hindi(query)


print("\n" + "=" * 65)
print(" HINDI TRANSLATION-ONLY SEARCH COMPLETED")
print("=" * 65)
