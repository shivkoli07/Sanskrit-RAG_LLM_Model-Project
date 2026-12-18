
import json
import numpy as np

from pathlib import Path
from sentence_transformers import SentenceTransformer


# ============================================================
# FILE PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

EMBEDDINGS_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "embeddings"
    / "bhagavad_gita_hindi_embeddings.npz"
)

METADATA_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "embeddings"
    / "bhagavad_gita_hindi_embedding_metadata.json"
)

MODEL_NAME = "sentence-transformers/LaBSE"

TOP_K = 5


# ============================================================
# LOAD DATA
# ============================================================

print("=" * 60)
print(" BHAGAVAD GITA HINDI SEMANTIC SEARCH")
print("=" * 60)

print("\nLoading Hindi embeddings...")

loaded = np.load(EMBEDDINGS_FILE)
embeddings = loaded["embeddings"]

with open(METADATA_FILE, "r", encoding="utf-8") as file:
    metadata_records = json.load(file)

if len(embeddings) != len(metadata_records):
    raise ValueError("Embedding and metadata counts do not match.")

if embeddings.shape[1] != 768:
    raise ValueError("Unexpected embedding dimension.")

print("Embeddings loaded:", len(embeddings))
print("Embedding dimensions:", embeddings.shape[1])


# ============================================================
# LOAD MODEL
# ============================================================

print("\nLoading LaBSE model...")

model = SentenceTransformer(MODEL_NAME)

print("Model loaded successfully.")


# ============================================================
# SEARCH FUNCTION
# ============================================================

def search_hindi(query, top_k=TOP_K):

    query = query.strip()

    if not query:
        print("Please enter a question.")
        return

    # Convert query into a normalized embedding
    query_embedding = model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True
    )[0]

    # Calculate cosine similarity
    scores = np.dot(embeddings, query_embedding)

    # Get highest-scoring results
    top_indices = np.argsort(scores)[::-1][:top_k]

    print("\n" + "=" * 60)
    print(" SEARCH RESULTS")
    print("=" * 60)

    print("Question:", query)

    for rank, index in enumerate(top_indices, start=1):

        record = metadata_records[index]

        chunk_id = record.get("chunk_id", "Unknown")

        metadata = record.get("metadata", {})

        chapter = metadata.get("chapter_number", "Unknown")
        verse = metadata.get("verse_number", "Unknown")

        translator = (
            metadata.get("translator")
            or metadata.get("author")
            or "Unknown"
        )

        text = record.get("text", "")

        print("\n" + "-" * 60)

        print("Rank:", rank)
        print("Chunk ID:", chunk_id)
        print(f"Reference: Chapter {chapter}, Verse {verse}")
        print("Translator:", translator)
        print("Similarity:", round(float(scores[index]), 4))

        print("\nRetrieved passage:")
        print(text[:1200])


# ============================================================
# INTERACTIVE SEARCH
# ============================================================

print("\nHindi semantic search is ready.")
print("Enter 'exit' to close.")

while True:

    query = input("\nअपना प्रश्न लिखें: ").strip()

    if query.lower() in ("exit", "quit"):
        print("\nHindi search closed.")
        break

    search_hindi(query)
