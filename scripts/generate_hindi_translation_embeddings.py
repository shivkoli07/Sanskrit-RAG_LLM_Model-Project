
import json
import numpy as np

from pathlib import Path
from sentence_transformers import SentenceTransformer


# ============================================================
# PATHS
# ============================================================

ROOT = Path(__file__).resolve().parent.parent

CHUNKS_FILE = (
    ROOT / "data" / "processed" / "rag"
    / "bhagavad_gita_rag_chunks.json"
)

OUTPUT_DIR = ROOT / "data" / "processed" / "embeddings"

OUTPUT_EMBEDDINGS = (
    OUTPUT_DIR / "bhagavad_gita_hindi_translation_embeddings.npz"
)

OUTPUT_METADATA = (
    OUTPUT_DIR / "bhagavad_gita_hindi_translation_metadata.json"
)

MODEL_NAME = "sentence-transformers/LaBSE"
BATCH_SIZE = 8


# ============================================================
# LOAD DATA
# ============================================================

print("=" * 60)
print(" HINDI TRANSLATION-ONLY EMBEDDINGS")
print("=" * 60)

with open(CHUNKS_FILE, "r", encoding="utf-8") as file:
    dataset = json.load(file)

chunks = dataset["chunks"]

hindi_records = []

for chunk in chunks:

    metadata = chunk.get("metadata", {})

    language = str(
        metadata.get("language", "")
    ).strip().lower()

    if language not in ("hindi", "hi", "हिंदी", "हिन्दी"):
        continue

    full_text = chunk.get("text", "")

    # Extract only the Hindi translation section.
    marker = "Translation:"

    if marker not in full_text:
        print("Skipping chunk without translation:", chunk.get("chunk_id"))
        continue

    translation = full_text.split(marker, 1)[1].strip()

    if not translation:
        continue

    hindi_records.append({
        "chunk_id": chunk["chunk_id"],
        "metadata": metadata,
        "translation": translation
    })


print("Hindi translation records:", len(hindi_records))

if len(hindi_records) != 1402:
    raise ValueError(
        f"Expected 1402 Hindi records, found {len(hindi_records)}. "
        "Inspect the source chunks before proceeding."
    )


# ============================================================
# INSPECT SAMPLES
# ============================================================

print("\nTranslation samples:")

for index, record in enumerate(hindi_records[:3], start=1):
    print(f"\nSample {index}:")
    print(record["translation"][:300])


# ============================================================
# LOAD MODEL
# ============================================================

print("\nLoading LaBSE model...")

model = SentenceTransformer(MODEL_NAME)

print("Model loaded successfully.")


# ============================================================
# GENERATE EMBEDDINGS
# ============================================================

texts = [
    record["translation"]
    for record in hindi_records
]

print("\nGenerating translation-only embeddings...")

embeddings = model.encode(
    texts,
    batch_size=BATCH_SIZE,
    convert_to_numpy=True,
    normalize_embeddings=True,
    show_progress_bar=True
)


# ============================================================
# VALIDATE
# ============================================================

if embeddings.shape != (1402, 768):
    raise ValueError(
        f"Unexpected embedding shape: {embeddings.shape}"
    )

if not np.isfinite(embeddings).all():
    raise ValueError("Non-finite embedding values detected.")

print("\nEmbedding shape:", embeddings.shape)


# ============================================================
# SAVE
# ============================================================

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

np.savez_compressed(
    OUTPUT_EMBEDDINGS,
    embeddings=embeddings
)

with open(
    OUTPUT_METADATA,
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        hindi_records,
        file,
        ensure_ascii=False,
        indent=4
    )


# ============================================================
# SUMMARY
# ============================================================

print("\n" + "=" * 60)
print(" TRANSLATION-ONLY EMBEDDINGS SUMMARY")
print("=" * 60)

print("Records:", len(hindi_records))
print("Embedding shape:", embeddings.shape)
print("Normalized:", np.allclose(
    np.linalg.norm(embeddings, axis=1),
    1.0,
    atol=1e-4
))

print("\nSaved files:")
print(OUTPUT_EMBEDDINGS)
print(OUTPUT_METADATA)

print("\nTranslation-only embedding generation successful!")
