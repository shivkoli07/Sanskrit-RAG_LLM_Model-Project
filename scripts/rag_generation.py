import re
import requests

from unified_multilingual_search import get_adjacent_context, retrieve


# ============================================================
# CONFIGURATION (100% LOCAL OLLAMA)
# ============================================================

MODEL_NAME = "qwen2.5:3b"
OLLAMA_URL = "http://localhost:11434/api/generate"

TOP_K = 5
MIN_SEMANTIC_SCORE = 0.38

SUPPORTED_LANGUAGES = {
    "english": "English",
    "hindi": "Hindi",
    "sanskrit": "Sanskrit"
}

INSUFFICIENT_EVIDENCE = (
    "I could not find sufficient supporting information "
    "in the available Bhagavad Gita, Valmiki Ramayana, and Mahabharata datasets."
)


# ============================================================
# LANGUAGE DETECTION & QUERY CLEANING
# ============================================================

def detect_language(text):

    if any("\u0900" <= char <= "\u097F" for char in text):
        return "Hindi"

    return "English"


def clean_search_query(text):
    """Strip trailing language/meta instructions before semantic retrieval."""
    cleaned = re.sub(
        r"(?i)\b(answer in hindi|in hindi|answer in english|in english|explain in hindi|explain in english)\b",
        "",
        text
    )
    cleaned = re.sub(r"(हिंदी में बताएं|हिंदी में उत्तर दें)", "", cleaned)
    return cleaned.strip() or text.strip()


# ============================================================
# PREPARE SOURCE EVIDENCE
# ============================================================

def prepare_evidence(results):

    evidence = []

    for index, result in enumerate(results, start=1):

        record = result.get("record", {})
        metadata = record.get("metadata", {})

        source = (
            result.get("source")
            or record.get("source")
            or metadata.get("text_name")
            or "Bhagavad Gita"
        )
        source_lower = source.lower()

        text = result.get("content", "").strip()

        if not text:
            text = record.get("text", "").strip()

        chapter = result.get(
            "chapter",
            metadata.get("chapter_number") or metadata.get("chapter")
        )

        verse = result.get(
            "verse",
            metadata.get("verse_number") or metadata.get("shloka")
        )

        if "ramayana" in source_lower:
            reference = f"Valmiki Ramayana | {chapter}, Shloka {verse}"
            translator = metadata.get("translator") or "Valmiki Ramayana Dataset"
        elif "mahabharata" in source_lower:
            reference = f"Mahabharata | {chapter}, Shloka {verse}"
            translator = metadata.get("translator") or "K. M. Ganguli (Itihasa Dataset)"
        else:
            reference = f"Bhagavad Gita | Chapter {chapter}, Verse {verse}"
            translator = metadata.get("translator") or "Original source"

        language = result.get(
            "language",
            metadata.get("language", "Unknown")
        )

        if not text:
            continue

        adjacent = {}
        if index <= 2 and record:
            try:
                adjacent = get_adjacent_context(
                    record,
                    language=language,
                    window=1
                )
            except Exception as err:
                print(f"[WARN] Adjacent lookup failed for {reference}: {err}")
                adjacent = {}

        evidence.append({
            "source_id": index,
            "source": source,
            "reference": reference,
            "chapter": chapter,
            "verse": verse,
            "language": language,
            "translator": translator,
            "text": text,
            "adjacent": adjacent
        })

    return evidence


# ============================================================
# BUILD GROUNDED PROMPT
# ============================================================

def build_prompt(question, evidence, answer_language="English"):

    evidence_text = ""

    for item in evidence[:5]:
        src_lower = item["source"].lower()
        if "ramayana" in src_lower or "mahabharata" in src_lower:
            ref_line = (
                f"Location: {item['chapter']}, Shloka {item['verse']}\n"
            )
        else:
            ref_line = (
                f"Chapter: {item['chapter']}\n"
                f"Verse: {item['verse']}\n"
            )

        adj = item.get("adjacent") or {}
        combined_text = item["text"]
        if "prev" in adj:
            combined_text = (
                f"[Shloka {adj['prev']['verse']}]: {adj['prev']['text']}\n"
                f"[Shloka {item['verse']}]: {combined_text}"
            )
        if "next" in adj:
            combined_text += f"\n[Shloka {adj['next']['verse']}]: {adj['next']['text']}"

        evidence_text += (
            f"\nSource {item['source_id']}\n"
            f"Book: {item['source']}\n"
            f"{ref_line}"
            f"Language: {item['language']}\n"
            f"Translator: {item['translator']}\n"
            f"Text:\n{combined_text}\n"
        )

    prompt = f"""
You are a careful Sanskrit literature educational assistant for GranthaSetu (covering the Bhagavad Gita, Valmiki Ramayana, and Mahabharata).

Answer the user's question in clear, detailed English using ONLY the supplied source evidence.

STRICT RULES:

1. Do not invent verses, quotations, character relationships, or references.
2. Do not use unsupported information from pretrained knowledge.
3. Explain retrieved passages accurately, thoroughly, and clearly.
4. If the evidence does not answer the question, acknowledge this honestly.
5. Distinguish original Sanskrit verses from translations.
6. Never attribute one translator's translation to another.
7. Include exact book, chapter/kanda/parva, and verse/shloka references for every supported claim.
8. Do not claim an interpretation is the only possible interpretation.
9. Answer in {answer_language}.
10. Do not invent Sanskrit verses or translations.
11. Only use quotation marks for exact text copied verbatim from evidence.
12. Clearly distinguish paraphrasing from direct quotations.
13. Do not confuse the meaning of one verse with another.
14. Do not describe a verse as teaching something unless its supplied text supports that explanation.
15. Never confuse character names or relationships across verses (e.g., do not mix up speakers, spouses, parents, or relatives).
16. If Source 1 includes [Shloka X-1] and [Shloka X], prioritize Source 1 FIRST for direct answers and speaker attribution.

If evidence is insufficient, respond:
"{INSUFFICIENT_EVIDENCE}"

USER QUESTION:
{question}

RETRIEVED SOURCE EVIDENCE:
{evidence_text}

Write a detailed, well-structured answer (about 250-350 words) in {answer_language} using ONLY the supplied evidence:
1. Direct Answer: State the answer/speaker clearly and note honestly if any detail is missing from the retrieved shlokas.
2. Passage Breakdown: Summarize what Sources 1-{min(len(evidence), 5)} and any neighboring shlokas say, quoting key lines verbatim where helpful.
3. Context & Lineage: Explain the narrative setting, speakers, or philosophical context mentioned in the supplied text.
4. Citations: List the exact Book, Parva/Kanda/Chapter, and Shloka/Verse references.
"""
    return prompt


# ============================================================
# GENERATE ANSWER USING LOCAL OLLAMA
# ============================================================

def generate_with_ollama(prompt):

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.1,
            "num_ctx": 4096,
            "num_predict": 900,
            "repeat_penalty": 1.15,
            "repeat_last_n": 128
        }
    }

    try:

        response = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=300
        )

        response.raise_for_status()

        data = response.json()

        answer = data.get("response", "").strip()
        done_reason = data.get("done_reason", "unknown")

        if not answer:
            raise RuntimeError(
                "Ollama returned an empty answer."
            )

        return {
            "answer": answer,
            "done": data.get("done", False),
            "done_reason": done_reason,
            "total_duration": data.get("total_duration"),
            "eval_count": data.get("eval_count")
        }

    except requests.exceptions.ConnectionError:

        raise RuntimeError(
            "Cannot connect to Ollama. "
            "Make sure Ollama is running."
        )

    except requests.exceptions.Timeout:

        raise RuntimeError(
            "Ollama response timed out. "
            "Try a shorter question."
        )

    except requests.exceptions.RequestException as error:

        raise RuntimeError(
            f"Ollama request failed: {error}"
        )


# ============================================================
# VALIDATE GENERATED REFERENCES (BHAGAVAD GITA)
# ============================================================

def validate_references(answer, evidence):

    allowed_bg_references = {
        (str(item["chapter"]), str(item["verse"]))
        for item in evidence
        if "ramayana" not in item["source"].lower()
        and "mahabharata" not in item["source"].lower()
        and item["chapter"] is not None
        and item["verse"] is not None
    }

    pattern = (
        r"(?i)(?:chapter\s+(\d+)\s*[,.:]?\s*"
        r"verse\s+(\d+)|"
        r"\bBG\s*(\d+)\s*[.:]\s*(\d+))"
    )

    found_references = []

    for match in re.finditer(pattern, answer):

        chapter = match.group(1) or match.group(3)
        verse = match.group(2) or match.group(4)

        reference = (chapter, verse)

        if reference not in found_references:
            found_references.append(reference)

    invalid_references = [
        reference
        for reference in found_references
        if reference not in allowed_bg_references
    ]

    return {
        "valid": len(invalid_references) == 0,
        "found_references": found_references,
        "invalid_references": invalid_references
    }


# ============================================================
# MAIN RAG PIPELINE
# ============================================================

def answer_question(question, language=None):

    question = question.strip()

    if not question:
        raise ValueError("Please enter a question.")

    if language is None:
        language = detect_language(question)

    if language not in SUPPORTED_LANGUAGES.values():
        raise ValueError(
            "Supported languages: English, Hindi, Sanskrit."
        )

    search_query = clean_search_query(question)

    # Guard against out-of-range Bhagavad Gita chapter requests (Gita has 18 chapters)
    ch_match = re.search(r"\b(?:chapter|adhyaya)\s+(\d+)\b|अध्याय\s*(\d+)", search_query.lower())
    if ("gita" in search_query.lower() or "गीता" in search_query) and ch_match:
        requested_ch = int(ch_match.group(1) or ch_match.group(2))
        if requested_ch < 1 or requested_ch > 18:
            return {
                "question": question,
                "answer": INSUFFICIENT_EVIDENCE,
                "sources": [],
                "status": "insufficient_evidence"
            }

    print("\nRetrieving relevant Bhagavad Gita / Ramayana / Mahabharata passages...")

    results = retrieve(search_query, language)

    if not results:

        return {
            "question": question,
            "answer": INSUFFICIENT_EVIDENCE,
            "sources": [],
            "status": "insufficient_evidence"
        }

    evidence = prepare_evidence(results)

    if not evidence:

        return {
            "question": question,
            "answer": INSUFFICIENT_EVIDENCE,
            "sources": [],
            "status": "insufficient_evidence"
        }

    exact_reference = any(
        result.get("combined_score", 0) >= 0.90
        for result in results
    )

    is_filtered_scope = bool(
        re.search(
            r"\b(chapter\s+\d+|bala kanda|ayodhya kanda|aranya kanda|"
            r"kishkindha kanda|sundara kanda|yuddha kanda|uttara kanda|"
            r"anukramanika parva|parva sangraha parva|adi parva|sabha parva|"
            r"vana parva|aranyaka parva|virata parva|udyoga parva|"
            r"bhishma parva|drona parva|karna parva|shalya parva|"
            r"sauptika parva|stri parva|shanti parva|anushasana parva|"
            r"ashvamedhika parva|ashramavasika parva|mausala parva|"
            r"mahaprasthanika parva|svargarohanika parva)\b",
            search_query.lower()
        )
    )

    best_semantic_score = max(
        result.get("semantic_score", 0)
        for result in results
    )

    if (
        best_semantic_score < MIN_SEMANTIC_SCORE
        and not exact_reference
        and not is_filtered_scope
    ):

        return {
            "question": question,
            "answer": INSUFFICIENT_EVIDENCE,
            "sources": [],
            "status": "insufficient_evidence"
        }

    # Check whether important question concepts appear in the evidence
    if language == "English" and not exact_reference:

        is_chapter_question = bool(
            re.search(r"\bchapter\s+\d+\b", search_query.lower())
        )

        is_karma_yoga_question = (
            "karma yoga" in search_query.lower()
        )

        if (
            not is_chapter_question
            and not is_karma_yoga_question
            and not is_filtered_scope
        ):

            ignored_words = {
                "what", "does", "this", "that", "with",
                "from", "about", "according", "bhagavad",
                "gita", "ramayana", "valmiki", "mahabharata",
                "parva", "shloka", "teach", "teaches", "say",
                "says", "explain", "describe", "tell", "main",
                "some", "have", "been", "being", "into",
                "their", "there", "they", "them", "which",
                "when", "where", "would", "could", "should",
                "discovery"
            }

            question_terms = {
                word
                for word in re.findall(r"[a-zA-Z0-9]{4,}", search_query.lower())
                if word not in ignored_words
            }

            evidence_text = " ".join(
                item.get("content", "").lower()
                for item in results
            )

            evidence_terms = set(
                re.findall(r"[a-zA-Z0-9]{4,}", evidence_text)
            )

            matched_terms = {
                question_word
                for question_word in question_terms
                if any(
                    question_word.startswith(evidence_word)
                    or evidence_word.startswith(question_word)
                    for evidence_word in evidence_terms
                )
            }

            coverage = (
                len(matched_terms) / len(question_terms)
                if question_terms else 1.0
            )

            if question_terms and (
                not matched_terms
                or (best_semantic_score < 0.50 and coverage < 0.50)
            ):
                return {
                    "question": question,
                    "answer": INSUFFICIENT_EVIDENCE,
                    "sources": [],
                    "status": "insufficient_evidence"
                }

    # Generate answers in English for highest factual accuracy & quality
    prompt = build_prompt(
        question,
        evidence,
        "English"
    )

    print(f"Generating grounded answer using local Ollama ({MODEL_NAME})...")

    generation = generate_with_ollama(prompt)

    answer = generation["answer"]

    if not generation["done"]:
        return {
            "question": question,
            "answer": answer,
            "sources": [],
            "status": "incomplete_generation",
            "generation": generation
        }

    reference_check = validate_references(
        answer,
        evidence
    )

    sources = [
        {
            "source": item["source"],
            "reference": item["reference"],
            "chapter": item["chapter"],
            "verse": item["verse"],
            "language": item["language"],
            "translator": item["translator"]
        }
        for item in evidence
    ]

    status = "completed"

    if not reference_check["valid"]:
        status = "reference_validation_warning"

    if generation["done_reason"] == "length":
        status = "incomplete_generation"

    return {
        "question": question,
        "answer": answer,
        "sources": sources,
        "status": status,
        "reference_validation": reference_check,
        "generation": generation
    }


# ============================================================
# INTERACTIVE TESTING
# ============================================================

if __name__ == "__main__":

    print("=" * 65)
    print(" GRANTHASETU RAG SYSTEM (GITA + RAMAYANA + MAHABHARATA)")
    print("=" * 65)

    while True:

        question = input(
            "\nEnter your question (or type exit): "
        ).strip()

        if question.lower() in {"exit", "quit"}:

            print("\nRAG system stopped.")
            break

        try:

            result = answer_question(question)

            print("\n" + "=" * 65)
            print("GENERATED ANSWER")
            print("=" * 65)

            print(result["answer"])

            print("\nSTATUS:", result["status"])

            if "reference_validation" in result:

                print(
                    "\nREFERENCE VALIDATION:",
                    result["reference_validation"]["valid"]
                )

                if result["reference_validation"]["invalid_references"]:

                    print(
                        "Unverified references:",
                        result["reference_validation"]["invalid_references"]
                    )

            if "generation" in result:

                print(
                    "\nGENERATION STOP REASON:",
                    result["generation"]["done_reason"]
                )

            print("\n" + "-" * 65)
            print("SOURCE REFERENCES")
            print("-" * 65)

            if result["sources"]:

                for source in result["sources"]:
                    print(
                        f"{source['reference']} "
                        f"| {source['translator']} "
                        f"| {source['language']}"
                    )

            else:

                print("No supporting sources found.")

            print("=" * 65)

        except Exception as error:

            print(f"\nERROR: {error}")