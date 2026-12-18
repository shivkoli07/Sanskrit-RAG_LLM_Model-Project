
import json
import re
import numpy as np

from pathlib import Path
from sentence_transformers import SentenceTransformer


# ============================================================
# CONFIGURATION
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

SEMANTIC_WEIGHT = 0.85
KEYWORD_WEIGHT = 0.15


# ============================================================
# HINDI TOKEN PROCESSING
# ============================================================

STOPWORDS = {
    "में", "का", "की", "के", "को", "से", "और",
    "है", "हैं", "था", "थे", "हो", "क्या", "कैसे",
    "क्यों", "किस", "किसका", "किसकी", "किसके",
    "एक", "ही", "भी", "तो", "पर", "यह", "वह",
    "अपने", "अपना", "अपनी", "किस प्रकार",
    "मनुष्य", "भगवद्गीता", "गीता"
}


def tokenize_hindi(text):

    tokens = re.findall(r"[\u0900-\u097F]+", text.lower())

    return [
        token for token in tokens
        if len(token) >= 2 and token not in STOPWORDS
    ]


def keyword_score(query, document):

    query_tokens = set(tokenize_hindi(query))
    document_tokens = set(tokenize_hindi(document))

    if not query_tokens:
        return 0.0

    matched = 0

    for query_word in query_tokens:

        found = any(
            query_word == document_word
            or (
                min(len(query_word), len(document_word)) >= 3
                and (
                    query_word.startswith(document_word)
                    or document_word.startswith(query_word)
                )
            )
            for document_word in document_tokens
        )

        if found:
            matched += 1

    return matched / len(query_tokens)


# ============================================================
# VERSE REFERENCE EXTRACTION
# ============================================================

def extract_verse_reference(query):

    patterns = [
        r"(?:अध्याय|chapter)\s*(\d+)\s*(?:का|की)?\s*(?:श्लोक|verse)\s*(\d+)",
        r"\b(\d{1,2})\s*[:.]\s*(\d{1,3})\b"
    ]

    for pattern in patterns:

        match = re.search(pattern, query, re.IGNORECASE)

        if match:
            return int(match.group(1)), int(match.group(2))

    return None


# ============================================================
# LOAD EMBEDDINGS AND METADATA
# ============================================================

print("=" * 65)
print(" BHAGAVAD GITA HINDI HYBRID RETRIEVAL SYSTEM")
print("=" * 65)

embedding_data = np.load(EMBEDDINGS_FILE)

embeddings = embedding_data["embeddings"]

with open(METADATA_FILE, "r", encoding="utf-8") as file:
    records = json.load(file)

if len(embeddings) != len(records):
    raise ValueError("Embedding and metadata counts do not match.")

print("Embeddings loaded:", embeddings.shape)
print("Metadata records:", len(records))


# ============================================================
# LOAD MODEL
# ============================================================

print("\nLoading LaBSE model...")

model = SentenceTransformer(MODEL_NAME)

print("Model loaded successfully.")


# ============================================================
# HYBRID RETRIEVAL
# ============================================================

def retrieve(query):

    # Semantic similarity
    query_embedding = model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True
    )[0]

    semantic_scores = np.dot(embeddings, query_embedding)

    # Keyword similarity
    keyword_scores = np.array([
        keyword_score(query, record.get("translation", ""))
        for record in records
    ])

    # Combined ranking score
    combined_scores = (
        SEMANTIC_WEIGHT * semantic_scores
        + KEYWORD_WEIGHT * keyword_scores
    )

    # Explicit chapter and verse reference
    reference = extract_verse_reference(query)

    if reference:

        chapter, verse = reference

        matching_indices = []

        for index, record in enumerate(records):

            metadata = record.get("metadata", {})

            record_chapter = metadata.get("chapter_number")
            record_verse = metadata.get("verse_number")

            if record_chapter is not None and record_verse is not None:

                if (
                    int(record_chapter) == chapter
                    and int(record_verse) == verse
                ):
                    matching_indices.append(index)

        if matching_indices:
            combined_scores[matching_indices] += 1.0

    # Sort by combined score
    ranked_indices = np.argsort(combined_scores)[::-1]

    # Keep one best translation per verse
    results = []
    seen_verses = set()

    for index in ranked_indices:

        record = records[index]
        metadata = record.get("metadata", {})

        chapter = metadata.get("chapter_number", "Unknown")
        verse = metadata.get("verse_number", "Unknown")

        verse_key = (chapter, verse)

        if verse_key in seen_verses:
            continue

        seen_verses.add(verse_key)

        results.append({
            "record": record,
            "semantic_score": float(semantic_scores[index]),
            "keyword_score": float(keyword_scores[index]),
            "combined_score": float(combined_scores[index])
        })

        if len(results) == TOP_K:
            break

    return results


# ============================================================
# DISPLAY RESULTS
# ============================================================

def search(query):

    print("\n" + "=" * 65)
    print("QUERY:", query)
    print("=" * 65)

    results = retrieve(query)

    for rank, result in enumerate(results, start=1):

        record = result["record"]
        metadata = record.get("metadata", {})

        chapter = metadata.get("chapter_number", "Unknown")
        verse = metadata.get("verse_number", "Unknown")

        translator = (
            metadata.get("translator")
            or metadata.get("author")
            or "Unknown"
        )

        print(f"\nRank {rank}")
        print(f"Reference: Chapter {chapter}, Verse {verse}")
        print("Chunk ID:", record.get("chunk_id"))
        print("Translator:", translator)

        print(
            "Semantic score:",
            round(result["semantic_score"], 4)
        )

        print(
            "Keyword score:",
            round(result["keyword_score"], 4)
        )

        print(
            "Combined score:",
            round(result["combined_score"], 4)
        )

        print("\nTranslation:")
        print(record.get("translation", "")[:700])


# ============================================================
# TEST QUERIES
# ============================================================

test_queries = [

    "भगवद्गीता में कर्मयोग का क्या अर्थ है?",

    "मन को कैसे नियंत्रित करना चाहिए?",

    "मनुष्य को अपने कर्मों के फल की चिंता क्यों नहीं करनी चाहिए?",

    "आत्मा का वास्तविक स्वरूप क्या है?",

    "मनुष्य परम शांति कैसे प्राप्त कर सकता है?",

    "अध्याय 2 का श्लोक 47 क्या कहता है?"

]


for query in test_queries:
    search(query)


# ============================================================
# COMPLETION
# ============================================================

print("\n" + "=" * 65)
print(" HINDI HYBRID RETRIEVAL COMPLETED")
print("=" * 65)
