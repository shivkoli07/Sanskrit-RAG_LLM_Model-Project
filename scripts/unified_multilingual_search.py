
import json
import re
import numpy as np

from pathlib import Path
from sentence_transformers import SentenceTransformer


# ============================================================
# CONFIGURATION
# ============================================================

ROOT = Path(__file__).resolve().parent.parent

CHUNKS_FILE = (
    ROOT / "data" / "processed" / "rag"
    / "bhagavad_gita_rag_chunks.json"
)

ENGLISH_SANSKRIT_EMBEDDINGS = (
    ROOT / "data" / "processed" / "embeddings"
    / "bhagavad_gita_embeddings.npz"
)

ENGLISH_SANSKRIT_METADATA = (
    ROOT / "data" / "processed" / "embeddings"
    / "bhagavad_gita_embedding_metadata.json"
)

HINDI_EMBEDDINGS = (
    ROOT / "data" / "processed" / "embeddings"
    / "bhagavad_gita_hindi_translation_embeddings.npz"
)

HINDI_METADATA = (
    ROOT / "data" / "processed" / "embeddings"
    / "bhagavad_gita_hindi_translation_metadata.json"
)

BHERI_MODEL = "Bheri/ithasa-labse-en-sa"
HINDI_MODEL = "sentence-transformers/LaBSE"

TOP_K = 5

SEMANTIC_WEIGHT = 0.85
KEYWORD_WEIGHT = 0.15


# ============================================================
# LOAD SOURCE CHUNKS
# ============================================================

print("=" * 70)
print(" UNIFIED BHAGAVAD GITA MULTILINGUAL RETRIEVAL")
print("=" * 70)

with open(CHUNKS_FILE, "r", encoding="utf-8") as file:
    chunk_data = json.load(file)

chunks = chunk_data["chunks"]

chunk_lookup = {
    chunk["chunk_id"]: chunk
    for chunk in chunks
}

print("\nSource chunks loaded:", len(chunks))


# ============================================================
# LOAD ENGLISH AND SANSKRIT INDEX
# ============================================================

english_sanskrit_data = np.load(
    ENGLISH_SANSKRIT_EMBEDDINGS
)

english_sanskrit_embeddings = (
    english_sanskrit_data["embeddings"]
)

with open(
    ENGLISH_SANSKRIT_METADATA,
    "r",
    encoding="utf-8"
) as file:
    english_sanskrit_records = json.load(file)

if len(english_sanskrit_embeddings) != len(
    english_sanskrit_records
):
    raise ValueError(
        "English/Sanskrit embedding metadata mismatch."
    )

if len(english_sanskrit_embeddings) != 4206:
    raise ValueError(
        "Expected 4206 English/Sanskrit embeddings."
    )

print(
    "English/Sanskrit embeddings:",
    english_sanskrit_embeddings.shape
)


# ============================================================
# LOAD HINDI INDEX
# ============================================================

hindi_data = np.load(HINDI_EMBEDDINGS)

hindi_embeddings = hindi_data["embeddings"]

with open(
    HINDI_METADATA,
    "r",
    encoding="utf-8"
) as file:
    hindi_records = json.load(file)

if len(hindi_embeddings) != len(hindi_records):
    raise ValueError("Hindi embedding metadata mismatch.")

if len(hindi_embeddings) != 1402:
    raise ValueError("Expected 1402 Hindi embeddings.")

print("Hindi embeddings:", hindi_embeddings.shape)


# ============================================================
# LOAD MODELS
# ============================================================

print("\nLoading Sanskrit-English model...")

bheri_model = SentenceTransformer(BHERI_MODEL)

print("Sanskrit-English model loaded.")

print("\nLoading Hindi model...")

hindi_model = SentenceTransformer(HINDI_MODEL)

print("Hindi model loaded.")


# ============================================================
# METADATA HELPERS
# ============================================================

def get_metadata(record):

    metadata = record.get("metadata", {})

    if isinstance(metadata, dict):
        return metadata

    return record


def get_chunk_id(record):

    return (
        record.get("chunk_id")
        or record.get("id")
    )


def get_language(record):

    metadata = get_metadata(record)

    return str(
        metadata.get("language")
        or record.get("language")
        or ""
    ).strip().lower()


def get_reference(record):

    metadata = get_metadata(record)

    chapter = (
        metadata.get("chapter_number")
        or metadata.get("chapter")
    )

    verse = (
        metadata.get("verse_number")
        or metadata.get("verse")
    )

    return chapter, verse


# ============================================================
# TOKENIZATION AND KEYWORD MATCHING
# ============================================================

STOPWORDS = {
    "the", "is", "are", "was", "were", "a", "an",
    "in", "on", "of", "to", "for", "and", "what",
    "how", "why", "should", "does", "do", "can",
    "में", "का", "की", "के", "को", "से", "और",
    "है", "हैं", "था", "थे", "हो", "क्या", "कैसे",
    "क्यों", "किस", "एक", "ही", "भी", "पर",
    "मनुष्य", "भगवद्गीता", "गीता"
}


def tokenize(text):

    return re.findall(
        r"[a-zA-Z]+|[\u0900-\u097F]+",
        text.lower()
    )


def keyword_score(query, document):

    query_tokens = {
        token for token in tokenize(query)
        if len(token) >= 2 and token not in STOPWORDS
    }

    document_tokens = set(tokenize(document))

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
# VERSE REFERENCE DETECTION
# ============================================================

def extract_reference(query):

    patterns = [
        r"(?:chapter|अध्याय)\s*(\d+)\s*(?:(?:का|की|के)\s*)?(?:verse|श्लोक)\s*(\d+)",
        r"\b(\d{1,2})\s*[:.]\s*(\d{1,3})\b"
    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            query,
            re.IGNORECASE
        )

        if match:
            return (
                int(match.group(1)),
                int(match.group(2))
            )

    return None


def extract_chapter(query):

    patterns = [
        r"\bchapter\s+(\d+)\b",
        r"\badhyaya\s+(\d+)\b",
        r"अध्याय\s*(\d+)"
    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            query,
            re.IGNORECASE
        )

        if match:
            chapter = int(match.group(1))

            if 1 <= chapter <= 18:
                return chapter

    return None


# ============================================================
# EXTRACT DISPLAY CONTENT
# ============================================================

def extract_display_text(record, language):

    chunk_id = get_chunk_id(record)

    chunk = chunk_lookup.get(chunk_id, {})

    if language == "Hindi":
        return record.get("translation", "")

    full_text = chunk.get("text", "")

    if language == "English":

        match = re.search(
            r"Translation:\s*(.*)",
            full_text,
            re.DOTALL
        )

        if match:
            return match.group(1).strip()

    if language == "Sanskrit":

        match = re.search(
            r"Sanskrit:\s*(.*?)(?:Transliteration:|$)",
            full_text,
            re.DOTALL
        )

        if match:
            return match.group(1).strip()

    return full_text


# ============================================================
# RETRIEVAL FUNCTION
# ============================================================

def retrieve(query, language):

    language = language.capitalize()

    if language not in ("Hindi", "English", "Sanskrit"):
        raise ValueError(
            "Language must be Hindi, English or Sanskrit."
        )

    # Select correct model and embedding index
    if language == "Hindi":

        model = hindi_model
        embeddings = hindi_embeddings
        records = hindi_records

    else:

        model = bheri_model
        embeddings = english_sanskrit_embeddings
        records = english_sanskrit_records

    # Select only the requested language
    selected_indices = []

    for index, record in enumerate(records):

        record_language = get_language(record)

        if record_language == language.lower():
            selected_indices.append(index)

    if not selected_indices:
        raise ValueError(
            f"No records found for language: {language}"
        )

    selected_embeddings = embeddings[selected_indices]

    selected_records = [
        records[index]
        for index in selected_indices
    ]

    # Restrict retrieval when a specific chapter is requested
    requested_chapter = extract_chapter(query)

    if requested_chapter is not None:

        chapter_positions = []

        for position, record in enumerate(selected_records):

            chapter, verse = get_reference(record)

            if (
                chapter is not None
                and int(chapter) == requested_chapter
            ):
                chapter_positions.append(position)

        selected_embeddings = selected_embeddings[
            chapter_positions
        ]

        selected_records = [
            selected_records[position]
            for position in chapter_positions
        ]

        if not selected_records:
            return []

    # ========================================================
    # ENGLISH CONCEPT-AWARE QUERY EXPANSION
    # ========================================================

    retrieval_query = query
    normalized_query = query.lower()

    if language == "English":

        concept_expansions = {

            "karma_yoga": {
                "triggers": [
                    "karma yoga",
                    "path of action",
                    "yoga of action"
                ],
                "expansion": (
                    "selfless action, performing obligatory duties, "
                    "without attachment to fruits or results of action, "
                    "equanimity in success and failure, "
                    "acting without selfishness or desire for rewards."
                )
            },

            "selfless_action": {
                "triggers": [
                    "selfless action",
                    "selfless work",
                    "selfless service"
                ],
                "expansion": (
                    "performing obligatory duties without attachment, "
                    "acting without desire for personal rewards, "
                    "renouncing the fruits of action, "
                    "doing one's duty without selfishness, "
                    "actions performed without desire or aversion."
                )
            },

            "detachment_from_results": {
                "triggers": [
                    "attachment to the fruits",
                    "attachment to fruits",
                    "attachment to results",
                    "without attachment",
                    "without expecting rewards",
                    "without expecting results"
                ],
                "expansion": (
                    "renouncing the fruits of actions, "
                    "performing duty without desire for results, "
                    "equanimity in success and failure, "
                    "acting without attachment to outcomes."
                )
            },

            "duty_and_action": {
                "triggers": [
                    "obligatory duties",
                    "performing duties",
                    "importance of action",
                    "importance of work",
                    "one's duty"
                ],
                "expansion": (
                    "prescribed action, performing obligatory duties, "
                    "action is superior to inaction, "
                    "doing one's duty without attachment, "
                    "performing actions without seeking rewards."
                )
            }
        }

        applied_concepts = []

        for concept, details in concept_expansions.items():

            if any(
                trigger in normalized_query
                for trigger in details["triggers"]
            ):
                applied_concepts.append(
                    details["expansion"]
                )

        if applied_concepts:

            retrieval_query += (
                " " + " ".join(applied_concepts)
            )

    # ========================================================
    # SEMANTIC SEARCH
    # ========================================================

    query_embedding = model.encode(
        [retrieval_query],
        convert_to_numpy=True,
        normalize_embeddings=True
    )[0]

    semantic_scores = np.dot(
        selected_embeddings,
        query_embedding
    )

    # ========================================================
    # KEYWORD SCORING
    # ========================================================

    keyword_scores = []

    for record in selected_records:

        document = extract_display_text(
            record,
            language
        )

        keyword_scores.append(
            keyword_score(retrieval_query, document)
        )

    keyword_scores = np.array(keyword_scores)

    # ========================================================
    # COMBINED SCORING
    # ========================================================

    combined_scores = (
        SEMANTIC_WEIGHT * semantic_scores
        + KEYWORD_WEIGHT * keyword_scores
    )

    # ========================================================
    # CORE KARMA YOGA REFERENCES
    # ========================================================

    karma_yoga_references = {
        (2, 47),
        (2, 48),
        (3, 8),
        (3, 19),
        (3, 30)
    }

    # Preserve existing Karma Yoga prioritization
    if (
        language == "English"
        and "karma yoga" in normalized_query
    ):

        for index, record in enumerate(selected_records):

            chapter, verse = get_reference(record)

            if chapter is not None and verse is not None:

                if (
                    int(chapter),
                    int(verse)
                ) in karma_yoga_references:

                    combined_scores[index] += 0.20

    # ========================================================
    # EXACT CHAPTER AND VERSE REFERENCE
    # ========================================================

    reference = extract_reference(query)

    if reference:

        target_chapter, target_verse = reference

        for index, record in enumerate(selected_records):

            chapter, verse = get_reference(record)

            if chapter is not None and verse is not None:

                if (
                    int(chapter) == target_chapter
                    and int(verse) == target_verse
                ):
                    combined_scores[index] += 1.0

    # ========================================================
    # RANK AND REMOVE DUPLICATE VERSES
    # ========================================================

    ranked_indices = np.argsort(combined_scores)[::-1]

    results = []
    seen_verses = set()

    result_limit = (
        8 if requested_chapter is not None else TOP_K
    )

    for index in ranked_indices:

        record = selected_records[index]

        chapter, verse = get_reference(record)

        verse_key = (
            chapter,
            verse,
            language
        )

        if verse_key in seen_verses:
            continue

        seen_verses.add(verse_key)

        results.append({
            "record": record,
            "language": language,
            "chapter": chapter,
            "verse": verse,
            "semantic_score": float(
                semantic_scores[index]
            ),
            "keyword_score": float(
                keyword_scores[index]
            ),
            "combined_score": float(
                combined_scores[index]
            ),
            "content": extract_display_text(
                record,
                language
            )
        })

        if len(results) >= result_limit:
            break

    return results


# ============================================================
# DISPLAY SEARCH RESULTS
# ============================================================

def search(query, language):

    print("\n" + "=" * 70)
    print("LANGUAGE:", language.upper())
    print("QUERY:", query)
    print("=" * 70)

    results = retrieve(query, language)

    for rank, result in enumerate(results, start=1):

        record = result["record"]
        metadata = get_metadata(record)

        translator = (
            metadata.get("translator")
            or metadata.get("author")
            or "Original Sanskrit"
        )

        print(f"\nRANK {rank}")

        print(
            f"Reference: Chapter {result['chapter']}, "
            f"Verse {result['verse']}"
        )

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

        print("\nContent:")
        print(result["content"][:600])


# ============================================================
# TEST ALL THREE LANGUAGES
# ============================================================

test_queries = [

    (
        "English",
        "What does the Bhagavad Gita teach about action without attachment to results?"
    ),

    (
        "English",
        "How can a person control the mind?"
    ),

    (
        "Hindi",
        "मनुष्य को अपने कर्मों के फल की चिंता क्यों नहीं करनी चाहिए?"
    ),

    (
        "Hindi",
        "मनुष्य परम शांति कैसे प्राप्त कर सकता है?"
    ),

    (
        "Sanskrit",
        "धर्मक्षेत्रे कुरुक्षेत्रे समवेता युयुत्सवः"
    ),

    (
        "English",
        "What does Chapter 2 Verse 47 say?"
    ),

    (
        "Hindi",
        "अध्याय 2 का श्लोक 47 क्या कहता है?"
    )
]


# Run demonstration queries only when executed directly
if __name__ == "__main__":

    for language, query in test_queries:
        search(query, language)

    print("\n" + "=" * 70)
    print(" UNIFIED MULTILINGUAL RETRIEVAL COMPLETED")
    print("=" * 70)


print("\n" + "=" * 70)
print(" UNIFIED MULTILINGUAL RETRIEVAL COMPLETED")
print("=" * 70)
