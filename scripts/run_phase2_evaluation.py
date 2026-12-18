
import json
import re
import sys
from pathlib import Path
from datetime import datetime

# ------------------------------------------------------------
# PROJECT IMPORT
# ------------------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from rag_generation import answer_question


# ------------------------------------------------------------
# EVALUATION CONFIGURATION
# ------------------------------------------------------------

TEST_CASES = [
    {
        "id": "E01",
        "category": "Exact verse",
        "question": "Explain Bhagavad Gita Chapter 2 Verse 47 in simple English.",
        "expected_references": [(2, 47)]
    },
    {
        "id": "E02",
        "category": "Conceptual",
        "question": "What does the Bhagavad Gita teach about controlling the mind?",
        "expected_references": []
    },
    {
        "id": "E03",
        "category": "Multi-verse concept",
        "question": "What are the main principles of Karma Yoga according to the Bhagavad Gita?",
        "expected_references": [(2, 47), (2, 48), (3, 8), (3, 19), (3, 30)]
    },
    {
        "id": "E04",
        "category": "Chapter summary",
        "question": "Summarize the main teachings of Bhagavad Gita Chapter 2 in simple English.",
        "expected_chapter": 2
    },
    {
        "id": "E05",
        "category": "Out of scope",
        "question": "What is the capital of Japan?",
        "expected_insufficient": True
    },
    {
        "id": "E06",
        "category": "Unsupported question",
        "question": "What does the Bhagavad Gita say about the discovery of electricity?",
        "expected_insufficient": True
    }
]


# ------------------------------------------------------------
# RESULT HELPERS
# ------------------------------------------------------------

def get_sources(result):
    if not isinstance(result, dict):
        return []

    for key in ("sources", "evidence", "source_references"):
        value = result.get(key)

        if isinstance(value, list):
            return value

    return []


def get_answer(result):
    if not isinstance(result, dict):
        return str(result)

    answer = result.get("answer", "")

    if isinstance(answer, dict):
        return answer.get("answer", str(answer))

    return str(answer)


def get_status(result):
    if isinstance(result, dict):
        return result.get("status", "unknown")

    return "unknown"


def get_source_reference(source):
    if not isinstance(source, dict):
        return None

    chapter = source.get("chapter")
    verse = source.get("verse")

    if chapter is None or verse is None:
        record = source.get("record", {})
        metadata = record.get("metadata", {}) if isinstance(record, dict) else {}

        chapter = chapter or metadata.get("chapter_number")
        verse = verse or metadata.get("verse_number")

    try:
        return int(chapter), int(verse)
    except (TypeError, ValueError):
        return None


def get_validation(result):
    if isinstance(result, dict):
        return result.get("reference_validation", "not_available")

    return "not_available"


# ------------------------------------------------------------
# RUN EVALUATION
# ------------------------------------------------------------

def main():

    print("=" * 65)
    print(" BHAGAVAD GITA RAG - PHASE 2 ENGLISH EVALUATION")
    print("=" * 65)

    print(f"\nTotal test cases: {len(TEST_CASES)}")
    print("Model: qwen2.5:1.5b")
    print("Language: English")
    print("\nStarting sequential evaluation...\n")

    results = []

    for test in TEST_CASES:

        print("\n" + "=" * 65)
        print(f"TEST {test['id']}: {test['category']}")
        print("=" * 65)

        print("\nQuestion:", test["question"])

        try:
            result = answer_question(test["question"])

            answer = get_answer(result)
            sources = get_sources(result)
            status = get_status(result)
            validation = get_validation(result)

            references = [
                reference
                for reference in (
                    get_source_reference(source)
                    for source in sources
                )
                if reference is not None
            ]

            references = list(dict.fromkeys(references))

            record = {
                "test_id": test["id"],
                "category": test["category"],
                "question": test["question"],
                "status": status,
                "answer": answer,
                "sources": sources,
                "retrieved_references": references,
                "reference_validation": validation,
                "raw_result": result
            }

            # ------------------------------------------------
            # AUTOMATED CHECKS
            # ------------------------------------------------

            if "expected_references" in test and test["expected_references"]:

                expected = set(test["expected_references"])
                actual = set(references)

                record["expected_reference_hits"] = sorted(
                    expected.intersection(actual)
                )

                record["expected_reference_coverage"] = round(
                    len(expected.intersection(actual)) / len(expected),
                    3
                )

            if "expected_chapter" in test:

                chapter = test["expected_chapter"]

                record["chapter_filter_pass"] = (
                    len(references) > 0
                    and all(ref[0] == chapter for ref in references)
                )

            if test.get("expected_insufficient"):

                record["insufficient_evidence_expected"] = (
                    status == "insufficient_evidence"
                )

            print("\nGENERATED ANSWER:\n")
            print(answer)

            print("\nSTATUS:", status)
            print("REFERENCE VALIDATION:", validation)

            print("\nRETRIEVED REFERENCES:")

            for chapter, verse in references:
                print(f"Bhagavad Gita {chapter}.{verse}")

            if "expected_reference_coverage" in record:
                print(
                    "\nEXPECTED VERSE COVERAGE:",
                    record["expected_reference_coverage"]
                )

            if "chapter_filter_pass" in record:
                print(
                    "\nCHAPTER FILTER:",
                    record["chapter_filter_pass"]
                )

            if "insufficient_evidence_expected" in record:
                print(
                    "\nABSTENTION CHECK:",
                    record["insufficient_evidence_expected"]
                )

            results.append(record)

        except Exception as error:

            print("\nTEST ERROR:", str(error))

            results.append({
                "test_id": test["id"],
                "category": test["category"],
                "question": test["question"],
                "status": "evaluation_error",
                "error": str(error)
            })

    # ------------------------------------------------------------
    # SAVE FULL REPORT
    # ------------------------------------------------------------

    report_directory = ROOT / "reports"
    report_directory.mkdir(exist_ok=True)

    report_path = (
        report_directory / "phase2_english_evaluation.json"
    )

    report = {
        "project": "Sanskrit RAG Project",
        "evaluation_phase": "Phase 2 - English Evaluation",
        "model": "qwen2.5:1.5b",
        "evaluation_date": datetime.now().isoformat(),
        "total_tests": len(TEST_CASES),
        "results": results
    }

    with report_path.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False, default=str)

    # ------------------------------------------------------------
    # FINAL SUMMARY
    # ------------------------------------------------------------

    completed = sum(
        1 for item in results
        if item.get("status") == "completed"
    )

    insufficient = sum(
        1 for item in results
        if item.get("status") == "insufficient_evidence"
    )

    incomplete = sum(
        1 for item in results
        if item.get("status") == "incomplete_generation"
    )

    errors = sum(
        1 for item in results
        if item.get("status") == "evaluation_error"
    )

    chapter_test = next(
        (item for item in results if item["test_id"] == "E04"),
        {}
    )

    print("\n" + "=" * 65)
    print(" PHASE 2 - FINAL EVALUATION SUMMARY")
    print("=" * 65)

    print(f"\nTotal tests: {len(results)}")
    print(f"Completed generations: {completed}")
    print(f"Insufficient evidence responses: {insufficient}")
    print(f"Incomplete generations: {incomplete}")
    print(f"Evaluation errors: {errors}")

    if "chapter_filter_pass" in chapter_test:
        print(
            "Chapter 2 filtering:",
            "PASS" if chapter_test["chapter_filter_pass"] else "FAIL"
        )

    print("\nDetailed report saved at:")
    print(report_path)

    print("\nIMPORTANT:")
    print("Automated checks do not establish semantic answer accuracy.")
    print("Review the saved answers and references before declaring")
    print("the evaluation successful.")

    print("\n" + "=" * 65)


if __name__ == "__main__":
    main()
