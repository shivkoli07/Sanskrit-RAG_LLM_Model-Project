
import json
import re
import unicodedata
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

OUTPUT_FILE = (
    ROOT / "data" / "processed" / "rag"
    / "multilingual_retrieval_reranked_report.json"
)

# Retrieve all unique verses before reranking.
retrieval.TOP_K = 1000

TOP_K = 5

# Experimental boosts. These will be evaluated, not assumed
# to be improvements.
KARMA_PHRASE_BOOST = 0.12
KARMA_TERM_BOOST = 0.025

MIND_STRONG_TERM_BOOST = 0.07
MIND_SUPPORT_TERM_BOOST = 0.025


# ============================================================
# HINDI CONCEPT DICTIONARY
# ============================================================


KARMA_PHRASES = [
    "कर्मफल",
    "कर्मोंकेफल",
    "कर्मकेफल",
    "कर्मोंकाफल",
    "कर्मकाफल",
    "फलोंमेंआसक्ति",
    "फलकीइच्छा",
    "फलकीआसक्ति",
    "फलप्राप्ति",
    "फलासक्ति",
    "कर्मफलकीइच्छा",
    "कर्मफलमेंआसक्ति",
    "निष्कामकर्म",
    "कर्मकरनेकाअधिकार",
    "कर्मकरनेमेंअधिकार",
]


KARMA_TERMS = [
    "कर्म",
    "फल",
    "फलों",
    "इच्छा",
    "आसक्ति",
    "निष्काम",
    "कर्तव्य",
]

MIND_STRONG_TERMS = [
    "चंचल",
    "अस्थिर",
    "दुर्निग्रह",
    "निग्रह",
]

MIND_SUPPORT_TERMS = [
    "मन",
    "संयम",
    "संयमित",
    "स्थिर",
    "एकाग्र",
    "वश",
    "अभ्यास",
    "वैराग्य",
]


# ============================================================
# TEXT NORMALIZATION
# ============================================================

def normalize_text(text):
    text = unicodedata.normalize("NFC", str(text or ""))
    text = text.lower()
    text = re.sub(r"[।॥,;:!?()\[\]{}\"'०-९0-9]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def compact_text(text):
    return normalize_text(text).replace(" ", "")


# ============================================================
# QUERY CONCEPT DETECTION
# ============================================================


def detect_concept(query):
    tokens = set(normalize_text(query).split())

    karma_triggers = {
    "कर्म",
    "कर्मों",
    "कर्मो",
    "कर्मके",
    "कर्मोंके",
    "कर्मफल",
    "कर्मफलों",
    "कर्मफलकी",
    "कर्मफलके",
    "फल",
    "फलों",
    "फलकी",
    "निष्काम",
    "फलासक्ति",
    "कर्तव्य"
}

    mind_triggers = {
        "मन", "मनको", "स्थिर", "स्थिरता",
        "नियंत्रित", "नियंत्रण", "संयम",
        "संयमित", "चंचल", "एकाग्र",
        "अभ्यास", "वैराग्य"
    }

    if tokens & karma_triggers:
        return "karma_fruits"

    if tokens & mind_triggers:
        return "mind_control"

    return None



# ============================================================
# CONCEPT RELEVANCE SCORING
# ============================================================

def calculate_concept_score(content, concept):
    normalized = compact_text(content)

    if concept == "karma_fruits":

        phrase_matches = sum(
            1 for phrase in KARMA_PHRASES
            if phrase in normalized
        )

        term_matches = sum(
            1 for term in KARMA_TERMS
            if term in normalized
        )

        score = (
            phrase_matches * KARMA_PHRASE_BOOST
            + term_matches * KARMA_TERM_BOOST
        )

        return min(score, 0.25), phrase_matches, term_matches

    if concept == "mind_control":

        strong_matches = sum(
            1 for term in MIND_STRONG_TERMS
            if term in normalized
        )

        support_matches = sum(
            1 for term in MIND_SUPPORT_TERMS
            if term in normalized
        )

        score = (
            strong_matches * MIND_STRONG_TERM_BOOST
            + support_matches * MIND_SUPPORT_TERM_BOOST
        )

        return min(score, 0.25), strong_matches, support_matches

    return 0.0, 0, 0


# ============================================================
# RERANK RESULTS
# ============================================================

def rerank_results(query, language, results):

    # Keep the existing ranking unchanged for English/Sanskrit.
    if language != "Hindi":
        return results

    concept = detect_concept(query)

    if concept is None:
        return results

    reranked = []

    for result in results:

        updated = dict(result)

        concept_score, primary_matches, secondary_matches = (
            calculate_concept_score(
                result.get("content", ""),
                concept
            )
        )

        updated["concept"] = concept
        updated["concept_score"] = round(concept_score, 6)
        updated["primary_matches"] = primary_matches
        updated["secondary_matches"] = secondary_matches

        updated["reranked_score"] = (
            float(result["combined_score"]) + concept_score
        )

        reranked.append(updated)

    reranked.sort(
        key=lambda item: item["reranked_score"],
        reverse=True
    )

    return reranked


# ============================================================
# EVALUATION
# ============================================================

def main():

    print("\n" + "=" * 70)
    print(" HINDI CONCEPT-AWARE RETRIEVAL EVALUATION")
    print("=" * 70)

    with open(EVALUATION_FILE, "r", encoding="utf-8") as file:
        evaluation_data = json.load(file)

    cases = evaluation_data["evaluation_cases"]

    report_cases = []

    total = len(cases)
    top1_correct = 0
    hit_at_5 = 0
    reciprocal_rank_sum = 0

    language_stats = {}

    for case in cases:

        case_id = case["id"]
        query = case["query"]
        language = case["language"]

        expected = {
            (int(item["chapter"]), int(item["verse"]))
            for item in case["expected_references"]
        }

        results = retrieval.retrieve(query, language)

        results = rerank_results(
    query,
    language,
    results
)
        top_results = results[:TOP_K]

        ranked_references = [
            (int(item["chapter"]), int(item["verse"]))
            for item in top_results
            if item["chapter"] is not None
            and item["verse"] is not None
        ]

        first_rank = next(
            (
                rank
                for rank, reference in enumerate(
                    ranked_references, start=1
                )
                if reference in expected
            ),
            None
        )

        top1 = (
            bool(ranked_references)
            and ranked_references[0] in expected
        )

        hit = first_rank is not None

        if top1:
            top1_correct += 1

        if hit:
            hit_at_5 += 1
            reciprocal_rank_sum += 1 / first_rank

        stats = language_stats.setdefault(
            language,
            {"total": 0, "top1": 0, "hit5": 0}
        )

        stats["total"] += 1
        stats["top1"] += int(top1)
        stats["hit5"] += int(hit)

        case_result = {
            "id": case_id,
            "language": language,
            "query": query,
            "expected_references": [
                {"chapter": chapter, "verse": verse}
                for chapter, verse in sorted(expected)
            ],
            "first_expected_rank": first_rank,
            "top1_correct": top1,
            "hit_at_5": hit,
            "results": [
                {
                    "chapter": item["chapter"],
                    "verse": item["verse"],
                    "original_score": item["combined_score"],
                    "concept_score": item.get("concept_score", 0),
                    "reranked_score": item.get(
                        "reranked_score",
                        item["combined_score"]
                    ),
                    "content": item["content"]
                }
                for item in top_results
            ]
        }

        report_cases.append(case_result)

        print(
            f"\n{case_id} | {language} | "
            f"Top-1: {'PASS' if top1 else 'FAIL'} | "
            f"Hit@5: {'PASS' if hit else 'FAIL'}"
        )

        print("Query:", query)

        for rank, item in enumerate(top_results, start=1):
            marker = (
                " <-- EXPECTED"
                if (
                    int(item["chapter"]),
                    int(item["verse"])
                ) in expected
                else ""
            )

            print(
                f"  {rank}. BG "
                f"{item['chapter']}.{item['verse']} "
                f"| Original: {item['combined_score']:.4f} "
                f"| Concept: {item.get('concept_score', 0):.4f} "
                f"| Final: {item.get('reranked_score', item['combined_score']):.4f}"
                f"{marker}"
            )

    overall = {
        "total_cases": total,
        "top1_accuracy": round(top1_correct / total, 4),
        "hit_rate_at_5": round(hit_at_5 / total, 4),
        "mrr": round(reciprocal_rank_sum / total, 4)
    }

    for language, stats in language_stats.items():
        count = stats["total"]

        stats["top1_accuracy"] = round(
            stats["top1"] / count, 4
        )

        stats["hit_rate_at_5"] = round(
            stats["hit5"] / count, 4
        )

    report = {
        "method": "Experimental Hindi concept-aware reranking",
        "overall_metrics": overall,
        "language_metrics": language_stats,
        "evaluation_cases": report_cases
    }

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(
            report,
            file,
            ensure_ascii=False,
            indent=4
        )

    print("\n" + "=" * 70)
    print(" RERANKING EVALUATION SUMMARY")
    print("=" * 70)

    print("Top-1 Accuracy:", overall["top1_accuracy"] * 100, "%")
    print("HitRate@5:", overall["hit_rate_at_5"] * 100, "%")
    print("MRR:", overall["mrr"])

    print("\nLanguage-wise results:")

    for language, stats in language_stats.items():
        print(
            language,
            "| Top-1:", stats["top1_accuracy"] * 100, "%",
            "| Hit@5:", stats["hit_rate_at_5"] * 100, "%"
        )

    print("\nReport saved to:")
    print(OUTPUT_FILE)


if __name__ == "__main__":
    main()
