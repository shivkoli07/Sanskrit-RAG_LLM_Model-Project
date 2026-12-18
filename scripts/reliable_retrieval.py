
import json
import re
import numpy as np
from query_expansion import expand_query
from pathlib import Path
from sentence_transformers import SentenceTransformer


# ==========================================
# CONFIGURATION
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
# NORMALIZATION
# ==========================================

def normalize_text(text):

    text = str(text).lower()
    text = re.sub(r"[^\w\s]", " ", text, flags=re.UNICODE)

    return " ".join(text.split())


def compact_text(text):

    return normalize_text(text).replace(" ", "")


# ==========================================
# LOAD DATA
# ==========================================

print("=" * 60)
print(" BHAGAVAD GITA RELIABLE RETRIEVAL")
print("=" * 60)

with open(CHUNKS_PATH, encoding="utf-8") as f:
    rag_data = json.load(f)

chunks = rag_data["chunks"]

with open(METADATA_PATH, encoding="utf-8") as f:
    metadata = json.load(f)

embeddings = np.load(EMBEDDINGS_PATH)["embeddings"]

if len(metadata) != len(embeddings):
    raise ValueError("Embedding and metadata count mismatch.")

chunk_lookup = {
    item["chunk_id"]: item
    for item in chunks
}

for item in metadata:

    if item["chunk_id"] not in chunk_lookup:
        raise ValueError(
            f"Missing source chunk: {item['chunk_id']}"
        )

print("RAG chunks:", len(chunks))
print("Embedded records:", len(metadata))
print("Embedding shape:", embeddings.shape)


# ==========================================
# LOAD MODEL
# ==========================================

print("\nLoading embedding model...")

model = SentenceTransformer(MODEL_NAME)

print("Model loaded successfully.")


# ==========================================
# EXTRACT ACTUAL CONTENT
# ==========================================

def extract_content(item):

    text = item["text"]
    meta = item["metadata"]

    if meta.get("language") == "Sanskrit":

        match = re.search(
            r"Sanskrit:\s*(.*?)(?:Transliteration:|$)",
            text,
            re.DOTALL
        )

        return match.group(1).strip() if match else text

    if meta.get("language") == "English":

        match = re.search(
            r"Translation:\s*(.*)",
            text,
            re.DOTALL
        )

        return match.group(1).strip() if match else text

    return text


documents = [
    {
        "chunk_id": item["chunk_id"],
        "metadata": item["metadata"],
        "content": extract_content(item),
        "full_text": item["text"]
    }
    for item in metadata
]

print("Searchable documents:", len(documents))


# ==========================================
# VERSE REFERENCE DETECTION
# ==========================================

def extract_verse_reference(query):

    patterns = [
        r"\bchapter\s*(\d{1,2})\s*[, ]*\s*verse\s*(\d{1,3})\b",
        r"\b(\d{1,2})\s*[:.]\s*(\d{1,3})\b"
    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            query,
            re.IGNORECASE
        )

        if match:

            chapter = int(match.group(1))
            verse = int(match.group(2))

            if 1 <= chapter <= 18 and 1 <= verse <= 100:
                return chapter, verse

    return None


# ==========================================
# EXACT SANSKRIT SEARCH
# ==========================================

def exact_sanskrit_search(query):

    query_normalized = compact_text(query)

    if not query_normalized:
        return []

    results = []

    for index, document in enumerate(documents):

        if document["metadata"].get("language") != "Sanskrit":
            continue

        content_normalized = compact_text(
            document["content"]
        )

        if query_normalized in content_normalized:

            results.append(index)

    return results


# ==========================================
# KEYWORD SCORING
# ==========================================

def keyword_search(query):

    query_tokens = set(normalize_text(query).split())

    scores = np.zeros(
        len(documents),
        dtype=np.float32
    )

    if not query_tokens:
        return scores

    stopwords = {
        "what", "does", "the", "is", "a", "an",
        "of", "in", "and", "to", "about",
        "bhagavad", "gita", "chapter", "verse",
        "teach", "explain", "meaning"
    }

    query_tokens = query_tokens - stopwords

    if not query_tokens:
        return scores

    for index, document in enumerate(documents):

        content_tokens = set(
            normalize_text(document["content"]).split()
        )

        overlap = query_tokens.intersection(content_tokens)

        scores[index] = (
            len(overlap) / len(query_tokens)
        )

    return scores


# ==========================================
# SEMANTIC SEARCH
# ==========================================

def semantic_search(query):

    query_vector = model.encode(
        [query],
        normalize_embeddings=True,
        convert_to_numpy=True
    )[0]

    return np.dot(embeddings, query_vector)


# ==========================================
# RESULT RANKING
# ==========================================


def retrieve(query):

    print("\nQuery:", query)

   
    # Expand the user's query
    expanded_query = expand_query(query)

    semantic_scores = semantic_search(query)
    keyword_scores = keyword_search(query)

    combined_scores = (
        SEMANTIC_WEIGHT * semantic_scores
        + KEYWORD_WEIGHT * keyword_scores
    )

    reference = extract_verse_reference(query)


    exact_matches = exact_sanskrit_search(query)

    # Explicit reference gets highest priority.
    if reference:

        chapter, verse = reference

        matching_indices = [
            i for i, doc in enumerate(documents)
            if doc["metadata"].get("chapter_number") == chapter
            and doc["metadata"].get("verse_number") == verse
        ]

        lower_query = query.lower()

        asks_meaning = any(
            word in lower_query
            for word in [
                "meaning", "explain", "teach",
                "translation", "what does"
            ]
        )

        preferred = [
            i for i in matching_indices
            if doc_type_is_translation(i)
        ] if asks_meaning else [
            i for i in matching_indices
            if doc_type_is_sanskrit(i)
        ]

        # English translation for English meaning requests.
        if asks_meaning:

            english = [
                i for i in preferred
                if documents[i]["metadata"].get("language")
                == "English"
            ]

            if english:
                preferred = english

        selected = preferred if preferred else matching_indices

        if selected:

            # Return requested reference first.
            ranked = selected + [
                i for i in np.argsort(combined_scores)[::-1]
                if i not in selected
            ]

        else:

            ranked = list(
                np.argsort(combined_scores)[::-1]
            )

    # Exact Sanskrit phrase gets priority.
    elif exact_matches:

        ranked = exact_matches + [
            i for i in np.argsort(combined_scores)[::-1]
            if i not in exact_matches
        ]

    else:

        ranked = list(
            np.argsort(combined_scores)[::-1]
        )

    # Remove duplicate verses.
    results = []
    seen_verses = set()

    for index in ranked:

        document = documents[index]
        meta = document["metadata"]

        key = (
            meta.get("chapter_number"),
            meta.get("verse_number")
        )

        if key in seen_verses:
            continue

        seen_verses.add(key)

        results.append({
            "chunk_id": document["chunk_id"],
            "chapter": key[0],
            "verse": key[1],
            "language": meta.get("language"),
            "document_type": meta.get("document_type"),
            "translator": meta.get("translator"),
            "semantic_score": float(semantic_scores[index]),
            "keyword_score": float(keyword_scores[index]),
            "combined_score": float(combined_scores[index]),
            "content": document["content"]
        })

        if len(results) >= TOP_K:
            break

    print("\nTOP RETRIEVED PASSAGES")

    for rank, result in enumerate(results, 1):

        print("\n" + "-" * 55)
        print("Rank:", rank)
        print("ID:", result["chunk_id"])
        print(
            f"Reference: Chapter {result['chapter']}, "
            f"Verse {result['verse']}"
        )
        print("Language:", result["language"])
        print("Type:", result["document_type"])
        print("Translator:", result["translator"])
        print("Semantic:", round(result["semantic_score"], 4))
        print("Keyword:", round(result["keyword_score"], 4))
        print("Combined:", round(result["combined_score"], 4))
        print("\nContent:")
        print(result["content"][:1200])

    return results


def doc_type_is_translation(index):

    return (
        documents[index]["metadata"].get("document_type")
        == "translation"
    )


def doc_type_is_sanskrit(index):

    return (
        documents[index]["metadata"].get("language")
        == "Sanskrit"
    )


# ==========================================
# INTERACTIVE SYSTEM
# ==========================================

if __name__ == "__main__":

    print("\nReliable retrieval is ready.")
    print("Type exit to close.")

    while True:

        query = input("\nEnter your question: ").strip()

        if query.lower() == "exit":
            break

        if query:
            retrieve(query)
