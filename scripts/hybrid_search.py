
import json
import re
import numpy as np

from pathlib import Path
from sentence_transformers import SentenceTransformer


# ==========================================
# PATHS AND CONFIGURATION
# ==========================================

ROOT = Path(__file__).resolve().parent.parent

CHUNKS_PATH = ROOT / "data/processed/rag/bhagavad_gita_rag_chunks.json"

METADATA_PATH = ROOT / "data/processed/embeddings/bhagavad_gita_embedding_metadata.json"

EMBEDDINGS_PATH = ROOT / "data/processed/embeddings/bhagavad_gita_embeddings.npz"

MODEL_NAME = "Bheri/ithasa-labse-en-sa"

TOP_K = 5

SEMANTIC_WEIGHT = 0.70
KEYWORD_WEIGHT = 0.30


# ==========================================
# TEXT NORMALIZATION
# ==========================================

def normalize_text(text):
    text = str(text).lower()
    text = re.sub(r"[^\w\s]", " ", text, flags=re.UNICODE)
    return " ".join(text.split())


def tokenize(text):
    return set(normalize_text(text).split())


# ==========================================
# LOAD EXISTING DATA
# ==========================================

print("=" * 60)
print(" BHAGAVAD GITA HYBRID RETRIEVAL SYSTEM")
print("=" * 60)

print("\nLoading RAG chunks...")

with open(CHUNKS_PATH, "r", encoding="utf-8") as file:
    chunk_data = json.load(file)

chunks = chunk_data["chunks"]

print("Chunks loaded:", len(chunks))


print("\nLoading embedding metadata...")

with open(METADATA_PATH, "r", encoding="utf-8") as file:
    metadata = json.load(file)

print("Metadata records:", len(metadata))


print("\nLoading embeddings...")

embedding_file = np.load(EMBEDDINGS_PATH)
embeddings = embedding_file["embeddings"]

print("Embedding shape:", embeddings.shape)



# ==========================================
# ALIGNMENT CHECK
# ==========================================

if len(metadata) != len(embeddings):
    raise ValueError(
        "Metadata and embedding counts do not match."
    )

# Create a lookup of all original RAG chunk IDs.
chunk_ids = {
    chunk["chunk_id"]
    for chunk in chunks
}

# Check that every embedded record exists in RAG chunks.
missing_ids = [
    item["chunk_id"]
    for item in metadata
    if item["chunk_id"] not in chunk_ids
]

if missing_ids:
    raise ValueError(
        f"{len(missing_ids)} embedding records "
        "are missing from the RAG dataset."
    )

print("\nChunk and embedding alignment verified.")
print("Original RAG chunks:", len(chunks))
print("Embedded records:", len(metadata))
print("Hindi chunks excluded:", len(chunks) - len(metadata))



# ==========================================
# LOAD MODEL
# ==========================================

print("\nLoading embedding model...")

model = SentenceTransformer(MODEL_NAME)

print("Embedding model loaded successfully.")


# ==========================================
# PREPARE KEYWORD DOCUMENTS
# ==========================================

documents = [item["text"] for item in metadata]

document_tokens = [tokenize(text) for text in documents]


# ==========================================
# KEYWORD SEARCH
# ==========================================


def calculate_keyword_scores(query):

    query_normalized = normalize_text(query)
    query_tokens = tokenize(query)

    scores = np.zeros(len(documents), dtype=np.float32)

    if not query_normalized:
        return scores

    query_compact = query_normalized.replace(" ", "")

    for index, document in enumerate(documents):

        document_normalized = normalize_text(document)
        document_compact = document_normalized.replace(" ", "")

        doc_tokens = document_tokens[index]

        if not doc_tokens:
            continue

        # 1. Exact phrase matching
        if query_compact in document_compact:
            scores[index] = 1.0
            continue

        # 2. Query token coverage
        overlap = len(query_tokens.intersection(doc_tokens))

        if query_tokens:
            coverage = overlap / len(query_tokens)
        else:
            coverage = 0.0

        scores[index] = coverage

    return scores



# ==========================================
# SEMANTIC SEARCH
# ==========================================

def calculate_semantic_scores(query):

    query_embedding = model.encode(
        [query],
        normalize_embeddings=True,
        convert_to_numpy=True
    )[0]

    scores = np.dot(embeddings, query_embedding)

    # Keep cosine scores in their natural range.
    return np.clip(scores, -1, 1)

# ==========================================
# VERSE REFERENCE DETECTION
# ==========================================

def extract_verse_reference(query):

    patterns = [
        r"\bchapter\s*(\d{1,2})\s*[, ]*\s*verse\s*(\d{1,3})\b",
        r"\b(\d{1,2})\s*[:.]\s*(\d{1,3})\b"
    ]

    for pattern in patterns:

        match = re.search(pattern, query, re.IGNORECASE)

        if match:
            chapter = int(match.group(1))
            verse = int(match.group(2))

            if 1 <= chapter <= 18 and 1 <= verse <= 100:
                return chapter, verse

    return None


# ==========================================
# COMBINED HYBRID SEARCH
# ==========================================

def hybrid_search(query, top_k=TOP_K):

    print("\n" + "=" * 60)
    print("QUERY:", query)
    print("=" * 60)

    semantic_scores = calculate_semantic_scores(query)

    keyword_scores = calculate_keyword_scores(query)

    combined_scores = (
        SEMANTIC_WEIGHT * semantic_scores
        + KEYWORD_WEIGHT * keyword_scores
    )

    # Prioritise explicitly requested chapter and verse.

    reference = extract_verse_reference(query)

    if reference:

        target_chapter, target_verse = reference

        query_lower = query.lower()

        asks_for_meaning = any(
            word in query_lower
            for word in [
                "meaning",
                "explain",
                "teach",
                "translation",
                "what does"
            ]
        )

        matching_indices = []

        for index, item in enumerate(metadata):

            meta = item["metadata"]

            if (
                meta.get("chapter_number") == target_chapter
                and meta.get("verse_number") == target_verse
            ):
                matching_indices.append(index)

        if matching_indices:

            # Prefer translations for meaning-related questions.
            preferred_type = (
                "translation" if asks_for_meaning
                else "original_verse"
            )

            preferred_indices = [
                index for index in matching_indices
                if metadata[index]["metadata"].get("document_type")
                == preferred_type
            ]

            # Prefer English translation when meaning is requested.
            if asks_for_meaning:

                english_indices = [
                    index for index in preferred_indices
                    if metadata[index]["metadata"].get("language")
                    == "English"
                ]

                if english_indices:
                    preferred_indices = english_indices

            selected_indices = (
                preferred_indices
                if preferred_indices
                else matching_indices
            )

            # Give the requested verse priority.
            combined_scores[selected_indices] += 1.0


    # Sort by combined score.
    ranked_indices = np.argsort(combined_scores)[::-1]

    results = []
    selected_verses = set()

    for index in ranked_indices:

        item = metadata[index]
        meta = item["metadata"]

        verse_key = (
            meta.get("book"),
            meta.get("chapter_number"),
            meta.get("verse_number")
        )

        # Keep only one result per verse.
        if verse_key in selected_verses:
            continue

        selected_verses.add(verse_key)

        result = {
            "chunk_id": item["chunk_id"],
            "chapter": meta.get("chapter_number"),
            "verse": meta.get("verse_number"),
            "language": meta.get("language"),
            "document_type": meta.get("document_type"),
            "translator": meta.get("translator"),
            "semantic_score": float(semantic_scores[index]),
            "keyword_score": float(keyword_scores[index]),
            "combined_score": float(combined_scores[index]),
            "text": item["text"]
        }

        results.append(result)

        if len(results) >= top_k:
            break

    # Display results.
    print("\nTOP RESULTS\n")

    for rank, result in enumerate(results, start=1):

        print("-" * 60)
        print(f"RANK: {rank}")
        print(f"CHUNK: {result['chunk_id']}")
        print(
            f"REFERENCE: Chapter {result['chapter']}, "
            f"Verse {result['verse']}"
        )
        print("LANGUAGE:", result["language"])
        print("TYPE:", result["document_type"])
        print("TRANSLATOR:", result["translator"])
        print(f"SEMANTIC SCORE: {result['semantic_score']:.4f}")
        print(f"KEYWORD SCORE: {result['keyword_score']:.4f}")
        print(f"COMBINED SCORE: {result['combined_score']:.4f}")
        print("\nCONTENT:")
        print(result["text"][:1000])

    print("\n" + "=" * 60)

    return results


# ==========================================
# INTERACTIVE SEARCH
# ==========================================

if __name__ == "__main__":

    print("\nHybrid search is ready.")
    print("Type 'exit' to stop.")

    while True:

        query = input("\nEnter your question or Sanskrit phrase: ").strip()

        if query.lower() == "exit":
            print("Search system closed.")
            break

        if not query:
            print("Please enter a valid query.")
            continue

        hybrid_search(query)
