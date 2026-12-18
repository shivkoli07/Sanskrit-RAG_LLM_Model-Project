
import re
import requests

from unified_multilingual_search import retrieve


# ============================================================
# CONFIGURATION
# ============================================================

MODEL_NAME = "qwen2.5:1.5b"
OLLAMA_URL = "http://localhost:11434/api/generate"

TOP_K = 5
MIN_RETRIEVAL_SCORE = 0.30

SUPPORTED_LANGUAGES = {
    "english": "English",
    "hindi": "Hindi",
    "sanskrit": "Sanskrit"
}

INSUFFICIENT_EVIDENCE = (
    "I could not find sufficient supporting information "
    "in the available Bhagavad Gita dataset."
)


# ============================================================
# LANGUAGE DETECTION
# ============================================================

def detect_language(text):

    if any("\u0900" <= char <= "\u097F" for char in text):
        return "Hindi"

    return "English"


# ============================================================
# PREPARE SOURCE EVIDENCE
# ============================================================

def prepare_evidence(results):

    evidence = []

    for index, result in enumerate(results, start=1):

        record = result.get("record", {})
        metadata = record.get("metadata", {})

        text = result.get("content", "").strip()

        if not text:
            text = record.get("text", "").strip()

        chapter = result.get(
            "chapter",
            metadata.get("chapter_number")
        )

        verse = result.get(
            "verse",
            metadata.get("verse_number")
        )

        translator = metadata.get(
            "translator",
            "Original source"
        )

        language = result.get(
            "language",
            metadata.get("language", "Unknown")
        )

        if not text:
            continue

        evidence.append({
            "source_id": index,
            "chapter": chapter,
            "verse": verse,
            "language": language,
            "translator": translator,
            "text": text
        })

    return evidence


# ============================================================
# BUILD GROUNDED PROMPT
# ============================================================


def build_prompt(question, evidence, answer_language):

    evidence_text = ""

    for item in evidence:
        evidence_text += (
            f"\nSource {item['source_id']}\n"
            f"Book: Bhagavad Gita\n"
            f"Chapter: {item['chapter']}\n"
            f"Verse: {item['verse']}\n"
            f"Language: {item['language']}\n"
            f"Translator: {item['translator']}\n"
            f"Text: {item['text']}\n"
        )

    english_instructions = ""

    if answer_language == "English":

        english_instructions = """
ENGLISH ANSWER INSTRUCTIONS:

1. Answer directly in simple, understandable English.
2. Explain the meaning of the evidence accurately.
3. Support important claims with chapter and verse references.
4. Do not repeat the same idea.
5. Do not invent interpretations or unsupported details.
6. Do not use unnecessary Sanskrit terminology.
7. Distinguish paraphrasing from direct quotations.

FOR CHAPTER SUMMARY QUESTIONS:

1. Give an overall summary instead of explaining every verse separately.
2. Identify the main teachings supported by the retrieved passages.
3. Organize related teachings into clear themes.
4. Explain each theme briefly in your own simple words.
5. Include relevant chapter and verse references.
6. Do not claim that the retrieved passages cover the entire chapter.
7. Do not force every retrieved verse into the summary.
8. Finish with a short conclusion.
"""

    prompt = f"""
You are a careful Bhagavad Gita educational assistant.

Answer the user's question using ONLY the supplied source evidence.

STRICT RULES:

1. Do not invent verses, quotations or references.
2. Do not use unsupported information from pretrained knowledge.
3. Explain retrieved passages accurately and simply.
4. If the evidence does not answer the question, acknowledge this.
5. Distinguish original Sanskrit verses from translations.
6. Never attribute one translator's translation to another.
7. Include chapter and verse references for supported claims.
8. Do not claim an interpretation is the only possible interpretation.
9. Answer in {answer_language}.
10. Do not invent Sanskrit verses or translations.
11. Only use quotation marks for exact text copied from evidence.
12. Clearly distinguish paraphrasing from direct quotations.
13. Do not invent information to make an answer longer.
14. Do not confuse the meaning of one verse with another.
15. Do not describe a verse as teaching something unless its supplied text supports that explanation.

{english_instructions}

If evidence is insufficient, respond:
"{INSUFFICIENT_EVIDENCE}"

USER QUESTION:
{question}

RETRIEVED SOURCE EVIDENCE:
{evidence_text}

Write a complete, concise and evidence-supported answer.
"""
    return prompt



# ============================================================
# GENERATE ANSWER USING OLLAMA
# ============================================================

def generate_with_ollama(prompt):

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.1,
            "num_ctx": 4096,
            "num_predict": 750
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
# VALIDATE GENERATED REFERENCES
# ============================================================

def validate_references(answer, evidence):

    allowed_references = {
        (str(item["chapter"]), str(item["verse"]))
        for item in evidence
        if item["chapter"] is not None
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
        if reference not in allowed_references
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

    print("\nRetrieving relevant Bhagavad Gita passages...")

    results = retrieve(question, language)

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
        result.get("combined_score", 0) >= 1.0
        for result in results
    )

    best_score = max(
        result.get("combined_score", 0)
        for result in results
    )

    if best_score < MIN_RETRIEVAL_SCORE and not exact_reference:

        return {
            "question": question,
            "answer": INSUFFICIENT_EVIDENCE,
            "sources": [],
            "status": "insufficient_evidence"
        }
    # Check whether important question concepts appear in the evidence
    if language == "English" and not exact_reference:

        import re

        # Chapter-summary questions are handled by chapter filtering
        is_chapter_question = bool(
            re.search(r"\bchapter\s+\d+\b", question.lower())
        )

        # Karma Yoga has its own concept-aware retrieval expansion
        is_karma_yoga_question = (
            "karma yoga" in question.lower()
        )

        if not is_chapter_question and not is_karma_yoga_question:

            ignored_words = {
                "what", "does", "this", "that", "with",
                "from", "about", "according", "bhagavad",
                "gita", "teach", "teaches", "say", "says",
                "explain", "describe", "tell", "main",
                "some", "have", "been", "being", "into",
                "their", "there", "they", "them", "which",
                "when", "where", "would", "could", "should",
                "discovery"
            }

            question_terms = {
                word
                for word in re.findall(r"[a-zA-Z]{4,}", question.lower())
                if word not in ignored_words
            }

            evidence_text = " ".join(
                item.get("content", "").lower()
                for item in results
            )

            evidence_terms = set(
                re.findall(r"[a-zA-Z]{4,}", evidence_text)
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

            # Abstain when none of the question's key concepts
            # are represented in the retrieved passages
            if question_terms and not matched_terms:
                return {
                    "question": question,
                    "answer": INSUFFICIENT_EVIDENCE,
                    "sources": [],
                    "status": "insufficient_evidence"
                }
    prompt = build_prompt(
        question,
        evidence,
        language
    )

    print("Generating grounded answer using local Qwen model...")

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
    print(" BHAGAVAD GITA RETRIEVAL-AUGMENTED GENERATION SYSTEM")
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
                        f"Bhagavad Gita "
                        f"{source['chapter']}.{source['verse']} "
                        f"| {source['translator']} "
                        f"| {source['language']}"
                    )

            else:

                print("No supporting sources found.")

            print("=" * 65)

        except Exception as error:

            print(f"\nERROR: {error}")
