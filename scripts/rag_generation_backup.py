
import json
import requests

from pathlib import Path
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

    for index, result in enumerate(results[:TOP_K], start=1):

        record = result.get("record", {})
        metadata = record.get("metadata", {})

        text = result.get("content", "").strip()

        if not text:
            text = record.get("text", "").strip()

        chapter = result.get("chapter", metadata.get("chapter_number"))
        verse = result.get("verse", metadata.get("verse_number"))

        translator = metadata.get("translator", "Original source")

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

    prompt = f"""
You are a careful Bhagavad Gita educational assistant.

Answer the user's question using ONLY the supplied source evidence.

STRICT RULES:

1. Do not invent verses, quotations, chapter numbers or references.
2. Do not use unsupported information from your pretrained knowledge.
3. Explain the retrieved passages accurately and simply.
4. If the evidence does not answer the question, clearly say so.
5. Distinguish the original verse from its translation.
6. Never attribute one translator's translation to another translator.
7. Include chapter and verse references for supported claims.
8. Do not claim that an interpretation is the only possible interpretation.
9. Answer in {answer_language}.
10. If the evidence is insufficient, say:
   "I could not find sufficient supporting information
   in the available Bhagavad Gita dataset."
11. Only use quotation marks for text copied exactly
    from the retrieved evidence.
12. Do not invent Sanskrit verses or translations.
13. If paraphrasing, clearly present it as an explanation,
    not as a direct quotation.
14. Mention the source reference next to the relevant explanation.
USER QUESTION:
{question}

RETRIEVED SOURCE EVIDENCE:
{evidence_text}

Write a clear, helpful answer with source references.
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
            "num_predict": 500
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

        return data.get("response", "").strip()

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

        raise RuntimeError(f"Ollama request failed: {error}")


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
            "answer": (
                "I could not find sufficient supporting information "
                "in the available Bhagavad Gita dataset."
            ),
            "sources": []
        }

    evidence = prepare_evidence(results)

    if not evidence:

        return {
            "question": question,
            "answer": (
                "I could not find sufficient supporting information "
                "in the available Bhagavad Gita dataset."
            ),
            "sources": []
        }

    # Exact reference queries are allowed to proceed even
    # when their semantic score is low.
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
            "answer": (
                "I could not find sufficiently relevant evidence "
                "in the available Bhagavad Gita dataset."
            ),
            "sources": []
        }

    prompt = build_prompt(
        question,
        evidence,
        language
    )

    print("Generating grounded answer using local Qwen model...")

    answer = generate_with_ollama(prompt)

    sources = [
        {
            "chapter": item["chapter"],
            "verse": item["verse"],
            "language": item["language"],
            "translator": item["translator"]
        }
        for item in evidence
    ]

    return {
        "question": question,
        "answer": answer,
        "sources": sources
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
