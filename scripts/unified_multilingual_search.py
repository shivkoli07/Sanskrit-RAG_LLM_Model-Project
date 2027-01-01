import json
import re
import numpy as np

from pathlib import Path
from sentence_transformers import SentenceTransformer

try:
    from rank_bm25 import BM25Okapi
    HAS_BM25 = True
except ImportError:
    HAS_BM25 = False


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

RAMAYANA_CHUNKS_FILE = ROOT / "data" / "ramayana_chunks.json"
RAMAYANA_EMBEDDINGS_FILE = ROOT / "data" / "ramayana_en_sa_embeddings.npy"

MAHABHARATA_CHUNKS_FILE = ROOT / "data" / "mahabharata_chunks.json"
MAHABHARATA_EMBEDDINGS_FILE = ROOT / "data" / "mahabharata_en_sa_embeddings.npy"

BHERI_MODEL = "Bheri/ithasa-labse-en-sa"
HINDI_MODEL = "sentence-transformers/LaBSE"

TOP_K = 5

SEMANTIC_WEIGHT = 0.80
KEYWORD_WEIGHT = 0.20

RAMAYANA_KANDAS = [
    "bala kanda",
    "ayodhya kanda",
    "aranya kanda",
    "kishkindha kanda",
    "sundara kanda",
    "yuddha kanda",
    "uttara kanda"
]

HINDI_RAMAYANA_KANDA_MAP = {
    "बाल कांड": "bala kanda",
    "बालकांड": "bala kanda",
    "अयोध्या कांड": "ayodhya kanda",
    "अयोध्याकांड": "ayodhya kanda",
    "अरण्य कांड": "aranya kanda",
    "अरण्यकांड": "aranya kanda",
    "किष्किंधा कांड": "kishkindha kanda",
    "किष्किंधाकांड": "kishkindha kanda",
    "सुंदर कांड": "sundara kanda",
    "सुंदरकांड": "sundara kanda",
    "युद्ध कांड": "yuddha kanda",
    "युद्धकांड": "yuddha kanda",
    "लंका कांड": "yuddha kanda",
    "उत्तर कांड": "uttara kanda",
    "उत्तरकांड": "uttara kanda",
}

HINDI_MAHABHARATA_PARVA_MAP = {
    "अनुक्रमणिका पर्व": "anukramanika parva",
    "पर्व संग्रह पर्व": "parva sangraha parva",
    "आदि पर्व": "adi parva",
    "आदिपर्व": "adi parva",
    "सभा पर्व": "sabha parva",
    "सभापर्व": "sabha parva",
    "वन पर्व": "vana parva",
    "वनपर्व": "vana parva",
    "आरण्यक पर्व": "aranyaka parva",
    "विराट पर्व": "virata parva",
    "विराटपर्व": "virata parva",
    "उद्योग पर्व": "udyoga parva",
    "उद्योगपर्व": "udyoga parva",
    "भीष्म पर्व": "bhishma parva",
    "भीष्मपर्व": "bhishma parva",
    "द्रोण पर्व": "drona parva",
    "द्रोणपर्व": "drona parva",
    "कर्ण पर्व": "karna parva",
    "कर्णपर्व": "karna parva",
    "शल्य पर्व": "shalya parva",
    "शल्यपर्व": "shalya parva",
    "सौप्तिक पर्व": "sauptika parva",
    "स्त्री पर्व": "stri parva",
    "शांति पर्व": "shanti parva",
    "शांतिपर्व": "shanti parva",
    "अनुशासन पर्व": "anushasana parva",
    "आश्वमेधिक पर्व": "ashvamedhika parva",
    "अश्वमेध पर्व": "ashvamedhika parva",
    "आश्रमवासिक पर्व": "ashramavasika parva",
    "मौसल पर्व": "mausala parva",
    "महाप्रस्थानिक पर्व": "mahaprasthanika parva",
    "स्वर्गारोहण पर्व": "svargarohanika parva",
    "स्वर्गारोहणिक पर्व": "svargarohanika parva",
}

HINDI_RAMAYANA_TERMS = (
    "रामायण", "वाल्मीकि", "राम", "श्री राम", "सीता", "हनुमान", "रावण", "लक्ष्मण", "कांड"
)

HINDI_MAHABHARATA_TERMS = (
    "महाभारत", "व्यास", "पांडव", "कौरव", "युधिष्ठिर", "भीम", "भीष्म",
    "द्रोण", "कर्ण", "द्रौपदी", "दुर्योधन", "शकुनि", "सौति", "जनमेजय", "पर्व"
)

MAHABHARATA_PARVA_ALIASES = {
    "anukramanika parva": ["anukramanika"],
    "parva sangraha parva": ["parva sangraha"],
    "adi parva": [
        "adi", "anukramanika", "parva sangraha", "paushya", "pauloma",
        "astika", "sambhava", "jatugriha", "hidimba", "bakavadha",
        "chaitraratha", "svayamvara", "vaivahika", "viduragamana",
        "rajyalambha", "arjunavanavasa", "subhadraharana", "khandavadaha"
    ],
    "sabha parva": [
        "sabha", "lokapala", "rajasuya", "jarasandha",
        "digvijaya", "shishupala", "dyuta", "anudyuta"
    ],
    "vana parva": [
        "vana", "aranyaka", "kirmira", "kairata", "indraloka",
        "nalopakhyana", "tirthayatra", "yaksha", "markandeya",
        "ghoshayatra", "draupadiharana", "pativrata",
        "kundalaharana", "araneya"
    ],
    "aranyaka parva": ["aranyaka", "vana"],
    "virata parva": ["virata", "pandava pravesha", "kichaka", "gograhana", "vaivahika"],
    "udyoga parva": [
        "udyoga", "sanjayayana", "prajagara", "sanatsujata",
        "yanasandhi", "bhagavadyana", "ambopakhyana"
    ],
    "bhishma parva": ["bhishma", "jambukhanda", "bhumi parva", "bhagavadgita"],
    "drona parva": [
        "drona", "samsaptaka", "abhimanyu", "pratijna",
        "jayadratha", "ghatotkacha", "narayanastra"
    ],
    "karna parva": ["karna"],
    "shalya parva": ["shalya", "hradapravesha", "gadayuddha", "sarasvata"],
    "sauptika parva": ["sauptika", "aishika"],
    "stri parva": ["stri", "jalapradanika", "shraddha"],
    "shanti parva": ["shanti", "rajadharmanushasana", "apaddharma", "mokshadharma"],
    "anushasana parva": ["anushasana", "danadharma"],
    "ashvamedhika parva": ["ashvamedhika", "anugita"],
    "ashramavasika parva": ["ashramavasika", "putradarshana", "naradagamana"],
    "mausala parva": ["mausala"],
    "mahaprasthanika parva": ["mahaprasthanika"],
    "svargarohanika parva": ["svargarohanika"],
}


# ============================================================
# LOAD SOURCE CHUNKS
# ============================================================

print("=" * 70)
print(" UNIFIED SANSKRIT RAG RETRIEVAL (GITA + RAMAYANA + MAHABHARATA)")
print("=" * 70)

with open(CHUNKS_FILE, "r", encoding="utf-8") as file:
    chunk_data = json.load(file)

chunks = chunk_data["chunks"]

chunk_lookup = {
    chunk["chunk_id"]: chunk
    for chunk in chunks
}

print("\nBhagavad Gita source chunks loaded:", len(chunks))


# ============================================================
# LOAD ENGLISH AND SANSKRIT INDEX (BHAGAVAD GITA)
# ============================================================

english_sanskrit_data = np.load(
    ENGLISH_SANSKRIT_EMBEDDINGS
)

english_sanskrit_embeddings = (
    english_sanskrit_data["embeddings"]
).astype("float32")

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
        "Expected 4206 English/Sanskrit Bhagavad Gita embeddings."
    )

print(
    "Gita English/Sanskrit embeddings:",
    english_sanskrit_embeddings.shape
)


# ============================================================
# LOAD & MERGE VALMIKI RAMAYANA INDEX
# ============================================================

if RAMAYANA_CHUNKS_FILE.exists() and RAMAYANA_EMBEDDINGS_FILE.exists():
    with open(RAMAYANA_CHUNKS_FILE, "r", encoding="utf-8") as file:
        ramayana_chunks = json.load(file)

    ramayana_embeddings = np.load(RAMAYANA_EMBEDDINGS_FILE).astype("float32")

    if len(ramayana_embeddings) != len(ramayana_chunks):
        raise ValueError(
            f"Ramayana mismatch: {len(ramayana_embeddings)} embeddings vs "
            f"{len(ramayana_chunks)} chunks."
        )

    for r_chunk in ramayana_chunks:
        chunk_lookup[r_chunk["chunk_id"]] = r_chunk

    english_sanskrit_records = english_sanskrit_records + ramayana_chunks
    english_sanskrit_embeddings = np.vstack(
        [english_sanskrit_embeddings, ramayana_embeddings]
    )

    print("Ramayana chunks merged:", len(ramayana_chunks))
else:
    print(
        "\n[INFO] Ramayana files not found in data/. "
        "Skipping Ramayana."
    )


# ============================================================
# LOAD & MERGE MAHABHARATA INDEX
# ============================================================

if MAHABHARATA_CHUNKS_FILE.exists() and MAHABHARATA_EMBEDDINGS_FILE.exists():
    with open(MAHABHARATA_CHUNKS_FILE, "r", encoding="utf-8") as file:
        mahabharata_chunks = json.load(file)

    mahabharata_embeddings = np.load(
        MAHABHARATA_EMBEDDINGS_FILE
    ).astype("float32")

    if len(mahabharata_embeddings) != len(mahabharata_chunks):
        raise ValueError(
            f"Mahabharata mismatch: {len(mahabharata_embeddings)} embeddings vs "
            f"{len(mahabharata_chunks)} chunks."
        )

    for m_chunk in mahabharata_chunks:
        chunk_lookup[m_chunk["chunk_id"]] = m_chunk

    english_sanskrit_records = english_sanskrit_records + mahabharata_chunks
    english_sanskrit_embeddings = np.vstack(
        [english_sanskrit_embeddings, mahabharata_embeddings]
    )

    print("Mahabharata chunks merged:", len(mahabharata_chunks))
else:
    print(
        "\n[INFO] Mahabharata files not found in data/. "
        "Skipping Mahabharata."
    )

print(
    "Total combined English/Sanskrit embeddings:",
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
print("BM25 enabled:", HAS_BM25)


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


def get_source(record):

    metadata = get_metadata(record)

    return str(
        record.get("source")
        or metadata.get("text_name")
        or "Bhagavad Gita"
    ).strip()


def get_language(record):

    metadata = get_metadata(record)

    return str(
        metadata.get("language")
        or record.get("language")
        or ""
    ).strip().lower()


def get_reference(record):

    metadata = get_metadata(record)
    source = get_source(record)
    source_lower = source.lower()

    if "ramayana" in source_lower:
        kanda = record.get("kanda") or metadata.get("kanda") or "Unknown Kanda"
        sarga = record.get("sarga") or metadata.get("sarga")
        verse = record.get("verse") or metadata.get("shloka")
        return f"{kanda}, Sarga {sarga}", verse

    if "mahabharata" in source_lower:
        chapter_label = record.get("chapter") or metadata.get("parva") or "Mahabharata"
        verse = record.get("verse") or metadata.get("verse_number")
        return chapter_label, verse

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
# TOKENIZATION AND KEYWORD MATCHING (BM25 + FALLBACK)
# ============================================================

STOPWORDS = {
    "the", "is", "are", "was", "were", "a", "an",
    "in", "on", "of", "to", "for", "and", "what",
    "how", "why", "should", "does", "do", "can",
    "did", "about", "with", "from", "into", "that",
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
# VERSE, CHAPTER, KANDA & PARVA DETECTION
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


def extract_kanda(query):

    q = query.lower()
    for kanda in RAMAYANA_KANDAS:
        if kanda in q:
            return kanda
    for hi_kanda, en_kanda in HINDI_RAMAYANA_KANDA_MAP.items():
        if hi_kanda in query:
            return en_kanda
    return None


def extract_parva(query):

    q = query.lower()
    for parva in MAHABHARATA_PARVA_ALIASES:
        if parva in q:
            return parva
    for hi_parva, en_parva in HINDI_MAHABHARATA_PARVA_MAP.items():
        if hi_parva in query:
            return en_parva
    return None


# ============================================================
# EXTRACT DISPLAY CONTENT
# ============================================================

def extract_display_text(record, language):

    chunk_id = get_chunk_id(record)
    source = get_source(record)
    source_lower = source.lower()
    metadata = get_metadata(record)
    chunk = chunk_lookup.get(chunk_id, {})

    if "ramayana" in source_lower:
        if language == "Sanskrit":
            return metadata.get("sanskrit") or chunk.get("content", "")
        explanation = (metadata.get("translation") or "").strip()
        comments = (metadata.get("comments") or "").strip()
        if explanation and comments:
            return f"{explanation}\nContext: {comments}"
        return explanation or comments or chunk.get("content", "")

    if "mahabharata" in source_lower:
        # Read directly from record first to bypass duplicate chunk_id overwrites in chunk_lookup
        raw_content = record.get("content") or chunk.get("content", "")
        if language == "Sanskrit":
            match = re.search(r"Sanskrit:\s*(.*?)(?:\nContext:|$)", raw_content, re.DOTALL)
            return match.group(1).strip() if match else raw_content
        en_part = re.split(r"\nSanskrit:", raw_content, maxsplit=1)[0].strip()
        ctx_match = re.search(r"\n(Context:.*)$", raw_content, re.DOTALL)
        if ctx_match:
            return f"{en_part}\n{ctx_match.group(1).strip()}"
        return en_part or raw_content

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
# ADJACENT-VERSE CONTEXT WINDOWING (CHAPTER-KEYED, COLLISION-SAFE)
# ============================================================

_ADJACENT_INDEX = None


def _build_adjacent_index():
    global _ADJACENT_INDEX
    if _ADJACENT_INDEX is not None:
        return _ADJACENT_INDEX

    index = {}
    all_records = list(english_sanskrit_records) + list(hindi_records)

    for rec in all_records:
        src = get_source(rec).lower()
        lang = get_language(rec)
        ref_chapter, ref_verse = get_reference(rec)

        if ref_verse is None or not str(ref_verse).isdigit():
            continue

        verse_num = int(ref_verse)
        # Key by chapter label (unique per parva/kanda) instead of colliding chunk_id prefixes
        section_key = str(ref_chapter).lower()
        key = (src, section_key, lang)
        bucket = index.setdefault(key, {})

        display_lang = "Hindi" if lang == "hindi" else "English"
        text = extract_display_text(rec, display_lang)
        if text and verse_num not in bucket:
            bucket[verse_num] = text.strip()

    _ADJACENT_INDEX = index
    return _ADJACENT_INDEX


def get_adjacent_context(record, language="English", window=1):
    """Return previous/next verse snippets from the same scripture & section."""
    src = get_source(record).lower()
    lang = "hindi" if str(language).lower() == "hindi" else get_language(record)
    ref_chapter, ref_verse = get_reference(record)

    if ref_verse is None or not str(ref_verse).isdigit():
        return {}

    verse_num = int(ref_verse)
    section_key = str(ref_chapter).lower()

    index = _build_adjacent_index()
    bucket = index.get((src, section_key, lang), {})

    neighbors = {}
    for offset in range(-window, window + 1):
        if offset == 0:
            continue
        neighbor_verse = verse_num + offset
        if neighbor_verse in bucket:
            label = "prev" if offset < 0 else "next"
            neighbors[label] = {
                "verse": neighbor_verse,
                "text": bucket[neighbor_verse][:600],
            }

    return neighbors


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

    # Select records matching requested language (or bilingual EN/SA epics)
    selected_indices = []
    target_lang = language.lower()

    for index, record in enumerate(records):

        record_language = get_language(record)

        if record_language == target_lang or (
            target_lang in ("english", "sanskrit")
            and record_language in ("en-sa", "english/sanskrit")
        ):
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

    # Restrict retrieval when a specific Bhagavad Gita chapter is requested
    requested_chapter = extract_chapter(query)

    if requested_chapter is not None:

        chapter_positions = []

        for position, record in enumerate(selected_records):

            src = get_source(record).lower()
            if "ramayana" in src or "mahabharata" in src:
                continue

            chapter, verse = get_reference(record)

            if (
                chapter is not None
                and str(chapter).isdigit()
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

    # Restrict retrieval when a specific Ramayana Kanda is requested
    requested_kanda = extract_kanda(query)

    if requested_kanda is not None and requested_chapter is None:

        kanda_positions = []

        for position, record in enumerate(selected_records):

            if "ramayana" not in get_source(record).lower():
                continue

            chapter_str, _ = get_reference(record)

            if requested_kanda in str(chapter_str).lower():
                kanda_positions.append(position)

        if kanda_positions:
            selected_embeddings = selected_embeddings[kanda_positions]
            selected_records = [
                selected_records[position]
                for position in kanda_positions
            ]

    # Restrict retrieval when a specific Mahabharata Parva is requested
    requested_parva = extract_parva(query)

    if (
        requested_parva is not None
        and requested_chapter is None
        and requested_kanda is None
    ):

        aliases = MAHABHARATA_PARVA_ALIASES[requested_parva]
        parva_positions = []

        for position, record in enumerate(selected_records):

            if "mahabharata" not in get_source(record).lower():
                continue

            chapter_str, _ = get_reference(record)
            chapter_lower = str(chapter_str).lower()

            if any(alias in chapter_lower for alias in aliases):
                parva_positions.append(position)

        if parva_positions:
            selected_embeddings = selected_embeddings[parva_positions]
            selected_records = [
                selected_records[position]
                for position in parva_positions
            ]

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
    # BM25 / KEYWORD SCORING
    # ========================================================

    documents = [
        extract_display_text(record, language)
        for record in selected_records
    ]

    if HAS_BM25 and documents:
        tokenized_docs = [
            [t for t in tokenize(doc) if len(t) >= 2 and t not in STOPWORDS]
            for doc in documents
        ]
        bm25 = BM25Okapi(tokenized_docs)
        query_tokens = [
            t for t in tokenize(retrieval_query)
            if len(t) >= 2 and t not in STOPWORDS
        ]
        raw_bm25 = bm25.get_scores(query_tokens)
        max_bm25 = float(np.max(raw_bm25)) if len(raw_bm25) > 0 else 0.0
        keyword_scores = (
            raw_bm25 / max_bm25 if max_bm25 > 0 else np.zeros_like(raw_bm25)
        )
    else:
        keyword_scores = np.array([
            keyword_score(retrieval_query, doc)
            for doc in documents
        ])

    # ========================================================
    # COMBINED SCORING
    # ========================================================

    combined_scores = (
        SEMANTIC_WEIGHT * semantic_scores
        + KEYWORD_WEIGHT * keyword_scores
    )

    # Gentle scripture-name boosting when user explicitly names Ramayana (EN or HI)
    if (
        any(w in normalized_query for w in ("ramayana", "valmiki", "rama", "sita", "hanuman", "ravana", "kanda"))
        or any(w in query for w in HINDI_RAMAYANA_TERMS)
    ):
        for index, record in enumerate(selected_records):
            if "ramayana" in get_source(record).lower():
                combined_scores[index] += 0.12

    # Gentle scripture-name boosting when user explicitly names Mahabharata (EN or HI)
    if (
        any(w in normalized_query for w in (
            "mahabharata", "vyasa", "pandava", "pandavas", "kaurava", "kauravas",
            "yudhishthira", "bhima", "bhishma", "drona", "karna", "draupadi",
            "duryodhana", "shakuni", "sauti", "janamejaya", "parva"
        ))
        or any(w in query for w in HINDI_MAHABHARATA_TERMS)
    ):
        for index, record in enumerate(selected_records):
            if "mahabharata" in get_source(record).lower():
                combined_scores[index] += 0.12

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

    if (
        language == "English"
        and "karma yoga" in normalized_query
    ):

        for index, record in enumerate(selected_records):

            src = get_source(record).lower()
            if "ramayana" in src or "mahabharata" in src:
                continue

            chapter, verse = get_reference(record)

            if (
                chapter is not None
                and verse is not None
                and str(chapter).isdigit()
                and str(verse).isdigit()
            ):

                if (
                    int(chapter),
                    int(verse)
                ) in karma_yoga_references:

                    combined_scores[index] += 0.20

    # ========================================================
    # EXACT CHAPTER AND VERSE REFERENCE (BHAGAVAD GITA)
    # ========================================================

    reference = extract_reference(query)

    if reference:

        target_chapter, target_verse = reference

        for index, record in enumerate(selected_records):

            src = get_source(record).lower()
            if "ramayana" in src or "mahabharata" in src:
                continue

            chapter, verse = get_reference(record)

            if (
                chapter is not None
                and verse is not None
                and str(chapter).isdigit()
                and str(verse).isdigit()
            ):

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
        source = get_source(record)
        chapter, verse = get_reference(record)

        verse_key = (
            source,
            chapter,
            verse,
            language
        )

        if verse_key in seen_verses:
            continue

        seen_verses.add(verse_key)

        results.append({
            "record": record,
            "source": source,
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
            "content": documents[index]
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
        source = result["source"]
        source_lower = source.lower()

        translator = (
            metadata.get("translator")
            or metadata.get("author")
            or (
                "Valmiki Ramayana Dataset" if "ramayana" in source_lower
                else "K. M. Ganguli (Itihasa Dataset)" if "mahabharata" in source_lower
                else "Original Sanskrit"
            )
        )

        print(f"\nRANK {rank} [{source}]")

        if "ramayana" in source_lower or "mahabharata" in source_lower:
            print(f"Reference: {result['chapter']}, Shloka {result['verse']}")
        else:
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
            "BM25/Keyword score:",
            round(result["keyword_score"], 4)
        )

        print(
            "Combined score:",
            round(result["combined_score"], 4)
        )

        print("\nContent:")
        print(result["content"][:600])


# ============================================================
# TEST ALL THREE LANGUAGES (GITA + RAMAYANA + MAHABHARATA)
# ============================================================

test_queries = [

    (
        "English",
        "What does the Bhagavad Gita teach about action without attachment to results?"
    ),

    (
        "English",
        "What qualities of Shri Rama did Sage Valmiki ask Narada about in the Ramayana?"
    ),

    (
        "English",
        "In the Mahabharata, who narrated the story to the sages at Naimisharanya?"
    ),

    (
        "English",
        "What does Chapter 2 Verse 47 say?"
    ),

    (
        "Hindi",
        "मनुष्य को अपने कर्मों के फल की चिंता क्यों नहीं करनी चाहिए?"
    ),

    (
        "Sanskrit",
        "धर्मक्षेत्रे कुरुक्षेत्रे समवेता युयुत्सवः"
    )
]


# Run demonstration queries only when executed directly
if __name__ == "__main__":

    for language, query in test_queries:
        search(query, language)

    print("\n" + "=" * 70)
    print(" UNIFIED MULTILINGUAL RETRIEVAL COMPLETED")
    print("=" * 70)