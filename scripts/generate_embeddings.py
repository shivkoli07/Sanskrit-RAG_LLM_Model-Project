
import json
import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer

# Project paths
ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    ROOT / "data" / "processed" / "rag"
    / "bhagavad_gita_rag_chunks.json"
)

OUTPUT_DIR = ROOT / "data" / "processed" / "embeddings"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "bhagavad_gita_embeddings.npz"
METADATA_FILE = OUTPUT_DIR / "bhagavad_gita_embedding_metadata.json"

MODEL_NAME = "Bheri/ithasa-labse-en-sa"

print("=" * 60)
print(" BHAGAVAD GITA EMBEDDING GENERATION")
print("=" * 60)

# Load chunks
with open(INPUT_FILE, "r", encoding="utf-8") as file:
    dataset = json.load(file)

chunks = dataset["chunks"]

# This model is intended for Sanskrit-English retrieval.
selected_chunks = [
    chunk for chunk in chunks
    if chunk.get("metadata", {}).get("language", "").lower()
    in ["sanskrit", "english"]
]

print("Total source chunks:", len(chunks))
print("Selected Sanskrit-English chunks:", len(selected_chunks))

# Load model
print("\nLoading embedding model...")
model = SentenceTransformer(MODEL_NAME)

# Extract text
texts = [chunk["text"] for chunk in selected_chunks]

# Generate normalized embeddings
print("\nGenerating embeddings...")
embeddings = model.encode(
    texts,
    batch_size=8,
    show_progress_bar=True,
    convert_to_numpy=True,
    normalize_embeddings=True
)

# Save numerical vectors
np.savez_compressed(
    OUTPUT_FILE,
    embeddings=embeddings
)

# Save matching chunk information
metadata = [
    {
        "chunk_id": chunk["chunk_id"],
        "text": chunk["text"],
        "metadata": chunk["metadata"]
    }
    for chunk in selected_chunks
]

with open(METADATA_FILE, "w", encoding="utf-8") as file:
    json.dump(
        metadata,
        file,
        ensure_ascii=False,
        indent=4
    )

print("\n" + "=" * 60)
print(" EMBEDDING GENERATION SUMMARY")
print("=" * 60)

print("Generated embeddings:", len(embeddings))
print("Embedding dimensions:", embeddings.shape[1])
print("Embedding dtype:", embeddings.dtype)
print("Vectors normalized: YES")

print("\nSaved files:")
print(OUTPUT_FILE)
print(METADATA_FILE)

print("\nEmbedding generation completed!")
