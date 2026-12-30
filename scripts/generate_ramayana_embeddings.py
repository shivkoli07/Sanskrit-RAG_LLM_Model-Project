
import json
import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer

# Project paths
ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    ROOT / "data" / "processed" / "ramayana"
    / "ramayana_processed.json"
)

OUTPUT_DIR = ROOT / "data" / "processed" / "ramayana" / "embeddings"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "ramayana_embeddings.npz"
METADATA_FILE = OUTPUT_DIR / "ramayana_embedding_metadata.json"

MODEL_NAME = "Bheri/ithasa-labse-en-sa"

print("=" * 60)
print(" RAMAYANA EMBEDDING GENERATION")
print("=" * 60)

# Load processed dataset
with open(INPUT_FILE, "r", encoding="utf-8") as file:
    dataset = json.load(file)

print("Total Ramayana records:", len(dataset))

# Extract retrieval text
records = [
    record for record in dataset
    if record.get("retrieval_text", "").strip()
]

texts = [record["retrieval_text"] for record in records]

print("Records selected for embedding:", len(records))

# Load embedding model
print("\nLoading embedding model...")
model = SentenceTransformer(MODEL_NAME)

# Generate normalized embeddings
print("\nGenerating embeddings...")
embeddings = model.encode(
    texts,
    batch_size=16,
    show_progress_bar=True,
    convert_to_numpy=True,
    normalize_embeddings=True
)

# Save numerical vectors
np.savez_compressed(
    OUTPUT_FILE,
    embeddings=embeddings
)

# Save matching metadata
metadata = [
    {
        "chunk_id": f"ramayana_{record['kanda'].lower().replace(' ', '_')}_"
                    f"sarga_{record['sarga']}_shloka_{record['shloka']}",
        "text": record["retrieval_text"],
        "metadata": {
            "book": "Ramayana",
            "kanda": record["kanda"],
            "sarga": record["sarga"],
            "shloka": record["shloka"],
            "reference": record["reference"],
            "transliteration": record["transliteration"],
            "translation": record["translation"],
            "explanation": record["explanation"],
            "comments": record["comments"]
        }
    }
    for record in records
]

with open(METADATA_FILE, "w", encoding="utf-8") as file:
    json.dump(
        metadata,
        file,
        ensure_ascii=False,
        indent=4
    )

print("\n" + "=" * 60)
print(" RAMAYANA EMBEDDING GENERATION SUMMARY")
print("=" * 60)

print("Generated embeddings:", len(embeddings))
print("Embedding dimensions:", embeddings.shape[1])
print("Embedding dtype:", embeddings.dtype)
print("Vectors normalized: YES")

print("\nSaved files:")
print(OUTPUT_FILE)
print(METADATA_FILE)

print("\nEmbedding generation completed!")
