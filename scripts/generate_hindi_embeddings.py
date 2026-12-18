
import json
import numpy as np

from pathlib import Path
from sentence_transformers import SentenceTransformer


# ============================================================
# PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

CHUNKS_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "rag"
    / "bhagavad_gita_rag_chunks.json"
)

OUTPUT_DIR = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "embeddings"
)

OUTPUT_EMBEDDINGS = (
    OUTPUT_DIR / "bhagavad_gita_hindi_embeddings.npz"
)

OUTPUT_METADATA = (
    OUTPUT_DIR / "bhagavad_gita_hindi_embedding_metadata.json"
)


# ============================================================
# MODEL CONFIGURATION
# ============================================================

MODEL_NAME = "sentence-transformers/LaBSE"

BATCH_SIZE = 8


# ============================================================
# LOAD HINDI CHUNKS
# ============================================================

print("=" * 60)
print(" BHAGAVAD GITA HINDI EMBEDDING GENERATION")
print("=" * 60)

print("\nLoading RAG chunks...")

with open(CHUNKS_FILE, "r", encoding="utf-8") as file:
    dataset = json.load(file)

chunks = dataset["chunks"]

print("Total source chunks:", len(chunks))


# ============================================================
# FILTER HINDI RECORDS
# ============================================================

hindi_chunks = []

for chunk in chunks:

    metadata = chunk.get("metadata", {})

    language = str(
        metadata.get("language", chunk.get("language", ""))
    ).strip().lower()

    if language in ("hindi", "hi", "हिंदी", "हिन्दी"):

        if chunk.get("text", "").strip():

            hindi_chunks.append(chunk)


print("Hindi chunks found:", len(hindi_chunks))

if not hindi_chunks:
    raise ValueError(
        "No Hindi chunks found. Check the language field."
    )

if len(hindi_chunks) != 1402:
    raise ValueError(
        f"Expected 1402 Hindi chunks, found {len(hindi_chunks)}. "
        "Check the dataset before generating embeddings."
    )


# ============================================================
# PREPARE TEXT
# ============================================================

texts = [
    chunk["text"].strip()
    for chunk in hindi_chunks
]

print("\nHindi text samples:")

for index, text in enumerate(texts[:3], start=1):

    print(f"\nSample {index}:")
    print(text[:300])


# ============================================================
# LOAD MULTILINGUAL MODEL
# ============================================================

print("\nLoading multilingual LaBSE model...")
print("The model may need to download the first time.")

model = SentenceTransformer(MODEL_NAME)

print("Model loaded successfully.")


# ============================================================
# TEST MODEL BEFORE FULL GENERATION
# ============================================================

print("\nTesting Hindi embedding generation...")

test_embeddings = model.encode(
    texts[:3],
    batch_size=3,
    convert_to_numpy=True,
    normalize_embeddings=True,
    show_progress_bar=False
)

print("Test embedding shape:", test_embeddings.shape)

if test_embeddings.shape[0] != 3:
    raise ValueError("Hindi embedding test failed.")

if not np.isfinite(test_embeddings).all():
    raise ValueError("Invalid numerical values in test embeddings.")

print("Hindi embedding test successful.")


# ============================================================
# GENERATE ALL HINDI EMBEDDINGS
# ============================================================

print("\nGenerating Hindi embeddings...")

embeddings = model.encode(
    texts,
    batch_size=BATCH_SIZE,
    convert_to_numpy=True,
    normalize_embeddings=True,
    show_progress_bar=True
)

print("\nEmbedding generation completed.")

print("Embedding shape:", embeddings.shape)


# ============================================================
# SAVE EMBEDDINGS
# ============================================================

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

np.savez_compressed(
    OUTPUT_EMBEDDINGS,
    embeddings=embeddings
)


# ============================================================
# SAVE MATCHING METADATA
# ============================================================

metadata_records = []

for chunk in hindi_chunks:

    metadata_records.append({
        "chunk_id": chunk["chunk_id"],
        "metadata": chunk.get("metadata", {}),
        "text": chunk["text"]
    })


with open(
    OUTPUT_METADATA,
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        metadata_records,
        file,
        ensure_ascii=False,
        indent=4
    )


# ============================================================
# FINAL SUMMARY
# ============================================================

print("\n" + "=" * 60)
print(" HINDI EMBEDDING SUMMARY")
print("=" * 60)

print("Model:", MODEL_NAME)
print("Hindi chunks:", len(hindi_chunks))
print("Generated embeddings:", embeddings.shape[0])
print("Embedding dimensions:", embeddings.shape[1])
print("Normalized:", np.allclose(
    np.linalg.norm(embeddings, axis=1),
    1.0,
    atol=1e-4
))

print("\nFiles saved:")

print(OUTPUT_EMBEDDINGS)
print(OUTPUT_METADATA)

print("\nHindi embedding generation successful!")
