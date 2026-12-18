
import json
import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parent.parent

EMBEDDING_FILE = (
    ROOT / "data" / "processed" / "embeddings"
    / "bhagavad_gita_embeddings.npz"
)

METADATA_FILE = (
    ROOT / "data" / "processed" / "embeddings"
    / "bhagavad_gita_embedding_metadata.json"
)

MODEL_NAME = "Bheri/ithasa-labse-en-sa"
TOP_K = 5

print("=" * 60)
print(" BHAGAVAD GITA SEMANTIC SEARCH")
print("=" * 60)

# Load saved embeddings
print("\nLoading embeddings...")

with np.load(EMBEDDING_FILE) as data:
    embeddings = data["embeddings"]

# Load matching chunk metadata
with open(METADATA_FILE, "r", encoding="utf-8") as file:
    metadata = json.load(file)

print("Embeddings loaded:", embeddings.shape)
print("Metadata records:", len(metadata))

# Load embedding model
print("\nLoading embedding model...")
model = SentenceTransformer(MODEL_NAME)

print("\nSemantic search is ready!")
print("Enter 'exit' to stop.")

while True:

    query = input("\nEnter your question: ").strip()

    if query.lower() == "exit":
        print("Search ended.")
        break

    if not query:
        print("Please enter a question.")
        continue

    # Convert query into an embedding
    query_embedding = model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    # Calculate cosine similarity
    scores = np.dot(
        embeddings,
        query_embedding[0]
    )

    # Retrieve top matching chunks
    top_indices = np.argsort(scores)[::-1][:TOP_K]

    print("\n" + "=" * 60)
    print(" TOP MATCHING BHAGAVAD GITA PASSAGES")
    print("=" * 60)

    for rank, index in enumerate(top_indices, start=1):

        result = metadata[index]
        details = result["metadata"]

        print(f"\nRESULT {rank}")
        print("-" * 50)

        print("Chunk ID:", result["chunk_id"])
        print("Language:", details.get("language"))
        print("Chapter:", details.get("chapter_number"))
        print("Verse:", details.get("verse_number"))
        print("Similarity:", round(float(scores[index]), 4))

        print("\nRetrieved text:")
        print(result["text"][:1200])

    print("\nSearch completed.")
