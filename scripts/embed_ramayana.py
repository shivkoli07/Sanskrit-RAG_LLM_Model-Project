import json
import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer

CHUNKS_PATH = Path("data/ramayana_chunks.json")
EMB_OUT_PATH = Path("data/ramayana_en_sa_embeddings.npy")

with open(CHUNKS_PATH, "r", encoding="utf-8") as f:
    chunks = json.load(f)

texts = [c["content"] for c in chunks]

print("Loading Bheri/ithasa-labse-en-sa ...")
model = SentenceTransformer("Bheri/ithasa-labse-en-sa")

print(f"Encoding {len(texts)} Ramayana chunks (this may take a few minutes on CPU)...")
embeddings = model.encode(
    texts,
    batch_size=32,
    show_progress_bar=True,
    normalize_embeddings=True
).astype("float32")

np.save(EMB_OUT_PATH, embeddings)
print(f"Saved embeddings with shape {embeddings.shape} to {EMB_OUT_PATH}")