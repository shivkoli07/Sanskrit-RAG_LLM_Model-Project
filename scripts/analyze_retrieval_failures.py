import json

from pathlib import Path
import unified_multilingual_search as retrieval


# ============================================================
# CONFIGURATION
# ============================================================

ROOT = Path(__file__).resolve().parent.parent

EVALUATION_FILE = (
    ROOT / "data" / "processed" / "rag"
    / "multilingual_retrieval_evaluation.json"
)

FAILED_CASE_IDS = [
    "EN004",
    "HI001",
    "HI004"
]

# Retrieve all unique verse results instead of only the top five.
retrieval.TOP_K = 1000


# ============================================================
# LOAD EVALUATION DATA
# ============================================================

with open(
    EVALUATION_FILE,
    "r",
    encoding="utf-8"
) as file:
    evaluation_data = json.load(file)

evaluation_cases = evaluation_data["evaluation_cases"]

failed_cases = [
    case for case in evaluation_cases
    if case["id"] in FAILED_CASE_IDS
]


# ============================================================
# ANALYZE EACH FAILED CASE
# ============================================================

print("\n" + "=" * 75)
print(" RETRIEVAL FAILURE ANALYSIS")
print("=" * 75)

for case in failed_cases:

    case_id = case["id"]
    language = case["language"]
    query = case["query"]

    expected_references = {
        (
            int(item["chapter"]),
            int(item["verse"])
        )
        for item in case["expected_references"]
    }

    print("\n" + "=" * 75)
    print("CASE:", case_id)
    print("LANGUAGE:", language)
    print("QUERY:", query)
    print("=" * 75)

    # Retrieve all unique verse results
    results = retrieval.retrieve(query, language)

    # Build reference-to-result mapping
    result_by_reference = {}

    for rank, result in enumerate(results, start=1):

        if result["chapter"] is None or result["verse"] is None:
            continue

        reference = (
            int(result["chapter"]),
            int(result["verse"])
        )

        result_by_reference[reference] = {
            "rank": rank,
            "semantic_score": result["semantic_score"],
            "keyword_score": result["keyword_score"],
            "combined_score": result["combined_score"],
            "content": result["content"]
        }

    # --------------------------------------------------------
    # EXPECTED VERSE ANALYSIS
    # --------------------------------------------------------

    print("\nEXPECTED VERSE ANALYSIS")

    for reference in sorted(expected_references):

        chapter, verse = reference

        print(
            f"\nExpected: Chapter {chapter}, Verse {verse}"
        )

        result = result_by_reference.get(reference)

        if result is None:
            print("Result: NOT FOUND")
            continue

        print("Combined rank:", result["rank"])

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

    # --------------------------------------------------------
    # TOP 10 RESULTS
    # --------------------------------------------------------

    print("\nTOP 10 RETRIEVED VERSES")

    for rank, result in enumerate(results[:10], start=1):

        reference = (
            int(result["chapter"]),
            int(result["verse"])
        )

        marker = (
            "  <-- EXPECTED"
            if reference in expected_references
            else ""
        )

        print(
            f"\nRank {rank}: "
            f"Chapter {reference[0]}, Verse {reference[1]}"
            f"{marker}"
        )

        print(
            "Semantic:",
            round(result["semantic_score"], 4),
            "| Keyword:",
            round(result["keyword_score"], 4),
            "| Combined:",
            round(result["combined_score"], 4)
        )

        print(
            "Content:",
            result["content"][:250].replace("\n", " ")
        )


# ============================================================
# COMPLETION
# ============================================================

print("\n" + "=" * 75)
print(" RETRIEVAL FAILURE ANALYSIS COMPLETED")
print("=" * 75)