
import json
import sys
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from unified_multilingual_search import retrieve as base_retrieve
from hindi_concept_reranking import rerank_results

INPUT_FILE = (
    ROOT / "data" / "processed" / "rag"
    / "expanded_retrieval_evaluation.json"
)

OUTPUT_FILE = (
    ROOT / "data" / "processed" / "rag"
    / "expanded_retrieval_evaluation_report.json"
)

TOP_K = 5
OUT_OF_SCOPE_THRESHOLD = 0.30


def load_json(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)


def retrieve_with_reranking(query, language):
    results = base_retrieve(query, language)

    results = rerank_results(
        query,
        language,
        results
    )

    return results


def get_reference(result):
    chapter = result.get("chapter")
    verse = result.get("verse")

    if chapter is None or verse is None:
        metadata = result.get("record", {}).get("metadata", {})
        chapter = metadata.get("chapter_number")
        verse = metadata.get("verse_number")

    if chapter is None or verse is None:
        return None

    return f"{chapter}:{verse}"


def get_score(result):
    return float(result.get("combined_score", 0.0))


def get_expected_references(case):
    return {
        f"{item['chapter']}:{item['verse']}"
        for item in case.get("expected_references", [])
    }


def evaluate():

    dataset = load_json(INPUT_FILE)
    cases = dataset["evaluation_cases"]

    individual_results = []
    answerable_metrics = []

    language_stats = defaultdict(
        lambda: {
            "total": 0,
            "top1_correct": 0,
            "hit_at_5": 0
        }
    )

    exact_reference_total = 0
    exact_reference_correct = 0

    out_total = 0
    out_correct = 0

    print("=" * 65)
    print("EXPANDED MULTILINGUAL RETRIEVAL EVALUATION")
    print("=" * 65)

    for index, case in enumerate(cases, start=1):

        case_id = case["id"]
        query = case["query"]
        language = case["language"]

        expected = get_expected_references(case)
        answerable = case["answerable"]

        print(f"\n[{index}/{len(cases)}] {case_id} | {language}")
        print(f"Query: {query}")

        retrieved = retrieve_with_reranking(query, language)
        retrieved = retrieved[:TOP_K]

        retrieved_references = [
            get_reference(item)
            for item in retrieved
        ]

        retrieved_references = [
            reference
            for reference in retrieved_references
            if reference is not None
        ]

        top_score = max(
            (get_score(item) for item in retrieved),
            default=0.0
        )

        if answerable:

            matching_ranks = [
                rank
                for rank, reference in enumerate(
                    retrieved_references,
                    start=1
                )
                if reference in expected
            ]

            expected_rank = (
                min(matching_ranks)
                if matching_ranks
                else None
            )

            top1_correct = (
                bool(retrieved_references)
                and retrieved_references[0] in expected
            )

            hit_at_5 = expected_rank is not None

            reciprocal_rank = (
                1.0 / expected_rank
                if expected_rank is not None
                else 0.0
            )

            answerable_metrics.append({
                "top1_correct": top1_correct,
                "hit_at_5": hit_at_5,
                "reciprocal_rank": reciprocal_rank
            })

            language_stats[language]["total"] += 1
            language_stats[language]["top1_correct"] += int(top1_correct)
            language_stats[language]["hit_at_5"] += int(hit_at_5)

            if case["question_type"] == "exact_reference":
                exact_reference_total += 1
                exact_reference_correct += int(top1_correct)

            individual_results.append({
                "id": case_id,
                "query": query,
                "language": language,
                "answerable": True,
                "expected_references": sorted(expected),
                "retrieved_references": retrieved_references,
                "top_score": top_score,
                "expected_rank": expected_rank,
                "top1_correct": top1_correct,
                "hit_at_5": hit_at_5,
                "reciprocal_rank": reciprocal_rank
            })

            print(f"Expected rank: {expected_rank}")
            print(f"Retrieved: {retrieved_references}")
            print(f"Top-1 correct: {top1_correct}")
            print(f"Hit@5: {hit_at_5}")

        else:

            out_total += 1

            detected_as_out_of_scope = (
                not retrieved
                or top_score < OUT_OF_SCOPE_THRESHOLD
            )

            out_correct += int(detected_as_out_of_scope)

            individual_results.append({
                "id": case_id,
                "query": query,
                "language": language,
                "answerable": False,
                "expected_references": [],
                "retrieved_references": retrieved_references,
                "top_score": top_score,
                "detected_as_out_of_scope": detected_as_out_of_scope,
                "correct": detected_as_out_of_scope
            })

            print(
                f"Out-of-scope detected: "
                f"{detected_as_out_of_scope}"
            )

    total_answerable = len(answerable_metrics)

    top1_accuracy = (
        sum(x["top1_correct"] for x in answerable_metrics)
        / total_answerable
        if total_answerable else 0.0
    )

    hit_rate_at_5 = (
        sum(x["hit_at_5"] for x in answerable_metrics)
        / total_answerable
        if total_answerable else 0.0
    )

    mrr = (
        sum(x["reciprocal_rank"] for x in answerable_metrics)
        / total_answerable
        if total_answerable else 0.0
    )

    language_report = {}

    for language, stats in language_stats.items():
        total = stats["total"]

        language_report[language] = {
            "total_questions": total,
            "top1_accuracy": stats["top1_correct"] / total,
            "hit_rate_at_5": stats["hit_at_5"] / total
        }

    report = {
        "dataset_name": dataset["dataset_name"],
        "total_questions": len(cases),
        "answerable_questions": total_answerable,
        "out_of_scope_questions": out_total,

        "retrieval_metrics": {
            "top1_accuracy": top1_accuracy,
            "hit_rate_at_5": hit_rate_at_5,
            "mean_reciprocal_rank": mrr,
            "exact_reference_accuracy": (
                exact_reference_correct / exact_reference_total
                if exact_reference_total else None
            ),
            "exact_reference_total": exact_reference_total
        },

        "out_of_scope_metrics": {
            "threshold": OUT_OF_SCOPE_THRESHOLD,
            "correctly_detected": out_correct,
            "total": out_total,
            "detection_accuracy": (
                out_correct / out_total
                if out_total else None
            ),
            "status": "provisional_threshold_not_calibrated"
        },

        "language_wise_metrics": language_report,
        "individual_results": individual_results
    }

    save_json(OUTPUT_FILE, report)

    print("\n" + "=" * 65)
    print("FINAL EXPANDED EVALUATION RESULTS")
    print("=" * 65)

    print(f"Total questions: {len(cases)}")
    print(f"Answerable questions: {total_answerable}")
    print(f"Out-of-scope questions: {out_total}")

    print(f"\nTop-1 Accuracy: {top1_accuracy * 100:.2f}%")
    print(f"HitRate@5: {hit_rate_at_5 * 100:.2f}%")
    print(f"MRR: {mrr:.4f}")

    if exact_reference_total:
        print(
            "Exact Reference Accuracy: "
            f"{exact_reference_correct / exact_reference_total * 100:.2f}%"
        )

    if out_total:
        print(
            "Out-of-Scope Detection Accuracy: "
            f"{out_correct / out_total * 100:.2f}%"
        )

    print("\nLANGUAGE-WISE PERFORMANCE")

    for language, stats in language_report.items():
        print(f"\n{language}")
        print(f"Top-1: {stats['top1_accuracy'] * 100:.2f}%")
        print(f"HitRate@5: {stats['hit_rate_at_5'] * 100:.2f}%")

    print("\nReport saved:")
    print(OUTPUT_FILE)


if __name__ == "__main__":
    evaluate()
