import json

from pathlib import Path
from collections import defaultdict

from unified_multilingual_search import retrieve


# ============================================================
# CONFIGURATION
# ============================================================

ROOT = Path(__file__).resolve().parent.parent

EVALUATION_FILE = (
    ROOT / "data" / "processed" / "rag"
    / "multilingual_retrieval_evaluation.json"
)

REPORT_FILE = (
    ROOT / "data" / "processed" / "rag"
    / "multilingual_retrieval_evaluation_report.json"
)

TOP_K = 5


# ============================================================
# LOAD EVALUATION DATASET
# ============================================================

print("=" * 70)
print(" MULTILINGUAL RETRIEVAL EVALUATION")
print("=" * 70)

with open(
    EVALUATION_FILE,
    "r",
    encoding="utf-8"
) as file:

    evaluation_data = json.load(file)

evaluation_cases = evaluation_data["evaluation_cases"]

print("\nEvaluation cases:", len(evaluation_cases))


# ============================================================
# METRIC CALCULATIONS
# ============================================================

def reference_key(reference):

    return (
        int(reference["chapter"]),
        int(reference["verse"])
    )


def result_key(result):

    return (
        int(result["chapter"]),
        int(result["verse"])
    )


def evaluate_case(case):

    language = case["language"]
    query = case["query"]

    expected_references = {
        reference_key(reference)
        for reference in case["expected_references"]
    }

    results = retrieve(query, language)[:TOP_K]

    retrieved_references = [
        result_key(result)
        for result in results
        if result["chapter"] is not None
        and result["verse"] is not None
    ]

    # Top-1 accuracy
    top1_correct = (
        len(retrieved_references) > 0
        and retrieved_references[0] in expected_references
    )

    # HitRate@5
    hit_at_5 = any(
        reference in expected_references
        for reference in retrieved_references
    )

    # Mean Reciprocal Rank
    reciprocal_rank = 0.0

    for rank, reference in enumerate(
        retrieved_references,
        start=1
    ):

        if reference in expected_references:

            reciprocal_rank = 1.0 / rank
            break

    # Exact-reference check
    exact_reference_correct = None

    if len(expected_references) == 1:

        expected = next(iter(expected_references))

        exact_reference_correct = (
            len(retrieved_references) > 0
            and retrieved_references[0] == expected
        )

    return {

        "id": case["id"],
        "language": language,
        "query": query,

        "expected_references": [
            {
                "chapter": chapter,
                "verse": verse
            }
            for chapter, verse in sorted(expected_references)
        ],

        "retrieved_references": [
            {
                "chapter": chapter,
                "verse": verse
            }
            for chapter, verse in retrieved_references
        ],

        "top1_correct": bool(top1_correct),
        "hit_at_5": bool(hit_at_5),
        "reciprocal_rank": reciprocal_rank,
        "exact_reference_correct": exact_reference_correct
    }


# ============================================================
# RUN EVALUATION
# ============================================================

case_results = []

for case_number, case in enumerate(
    evaluation_cases,
    start=1
):

    print("\n" + "-" * 70)

    print(
        f"CASE {case_number}/{len(evaluation_cases)}"
    )

    print("ID:", case["id"])
    print("Language:", case["language"])
    print("Query:", case["query"])

    result = evaluate_case(case)

    case_results.append(result)

    print(
        "Expected:",
        result["expected_references"]
    )

    print(
        "Retrieved:",
        result["retrieved_references"]
    )

    print(
        "Top-1:",
        "PASS" if result["top1_correct"] else "FAIL"
    )

    print(
        "Hit@5:",
        "PASS" if result["hit_at_5"] else "FAIL"
    )

    print(
        "Reciprocal Rank:",
        round(result["reciprocal_rank"], 4)
    )


# ============================================================
# OVERALL METRICS
# ============================================================

total_cases = len(case_results)

top1_correct_count = sum(
    result["top1_correct"]
    for result in case_results
)

hit_at_5_count = sum(
    result["hit_at_5"]
    for result in case_results
)

mrr = (
    sum(
        result["reciprocal_rank"]
        for result in case_results
    ) / total_cases
    if total_cases else 0.0
)

top1_accuracy = (
    top1_correct_count / total_cases * 100
    if total_cases else 0.0
)

hit_rate_at_5 = (
    hit_at_5_count / total_cases * 100
    if total_cases else 0.0
)


# ============================================================
# LANGUAGE-WISE METRICS
# ============================================================

language_groups = defaultdict(list)

for result in case_results:

    language_groups[result["language"]].append(result)


language_metrics = {}

for language, results in language_groups.items():

    count = len(results)

    language_metrics[language] = {

        "total_cases": count,

        "top1_accuracy": round(
            sum(r["top1_correct"] for r in results)
            / count * 100,
            2
        ),

        "hit_rate_at_5": round(
            sum(r["hit_at_5"] for r in results)
            / count * 100,
            2
        ),

        "mrr": round(
            sum(r["reciprocal_rank"] for r in results)
            / count,
            4
        )
    }


# ============================================================
# EXACT REFERENCE METRICS
# ============================================================

exact_cases = [
    result
    for result in case_results
    if result["exact_reference_correct"] is not None
]

exact_reference_accuracy = None

if exact_cases:

    exact_reference_accuracy = round(
        sum(
            result["exact_reference_correct"]
            for result in exact_cases
        ) / len(exact_cases) * 100,
        2
    )


# ============================================================
# DISPLAY SUMMARY
# ============================================================

print("\n")
print("=" * 70)
print(" MULTILINGUAL RETRIEVAL EVALUATION SUMMARY")
print("=" * 70)

print("\nTotal evaluation cases:", total_cases)

print(
    "Top-1 accuracy:",
    f"{top1_accuracy:.2f}%"
)

print(
    "HitRate@5:",
    f"{hit_rate_at_5:.2f}%"
)

print(
    "Mean Reciprocal Rank (MRR):",
    round(mrr, 4)
)

print(
    "Exact reference accuracy:",
    (
        f"{exact_reference_accuracy:.2f}%"
        if exact_reference_accuracy is not None
        else "Not available"
    )
)


# ============================================================
# LANGUAGE SUMMARY
# ============================================================

print("\nLANGUAGE-WISE PERFORMANCE")

for language, metrics in language_metrics.items():

    print("\nLanguage:", language)

    print(
        "Top-1 accuracy:",
        f"{metrics['top1_accuracy']:.2f}%"
    )

    print(
        "HitRate@5:",
        f"{metrics['hit_rate_at_5']:.2f}%"
    )

    print(
        "MRR:",
        metrics["mrr"]
    )


# ============================================================
# SAVE REPORT
# ============================================================

report = {

    "evaluation_name": evaluation_data["dataset_name"],

    "total_cases": total_cases,

    "overall_metrics": {

        "top1_accuracy": round(top1_accuracy, 2),

        "hit_rate_at_5": round(hit_rate_at_5, 2),

        "mean_reciprocal_rank": round(mrr, 4),

        "exact_reference_accuracy": exact_reference_accuracy
    },

    "language_metrics": language_metrics,

    "case_results": case_results
}


with open(
    REPORT_FILE,
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        report,
        file,
        ensure_ascii=False,
        indent=4
    )


print("\nEvaluation report saved at:")
print(REPORT_FILE)

print("\n" + "=" * 70)
print(" MULTILINGUAL EVALUATION COMPLETED")
print("=" * 70)