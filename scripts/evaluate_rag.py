import time
import json
from pathlib import Path
from unified_multilingual_search import retrieve
from rag_generation import answer_question

# ============================================================
# GOLD-STANDARD BENCHMARK SUITE (18 TEST CASES)
# ============================================================

EVAL_CASES = [
    # --- BHAGAVAD GITA (Retrieval + Generation) ---
    {
        "id": "BG-01",
        "category": "Exact Verse Lookup",
        "language": "English",
        "query": "What does Chapter 2 Verse 47 say?",
        "expected_source": "Bhagavad Gita",
        "expected_ref_contains": ["2", "47"],
        "must_abstain": False,
    },
    {
        "id": "BG-02",
        "category": "Conceptual (English)",
        "language": "English",
        "query": "What does the Bhagavad Gita teach about action without attachment to results?",
        "expected_source": "Bhagavad Gita",
        "expected_ref_contains": ["2", "47"],
        "must_abstain": False,
    },
    {
        "id": "BG-03",
        "category": "Karma Yoga Expansion",
        "language": "English",
        "query": "What is Karma Yoga according to the Bhagavad Gita?",
        "expected_source": "Bhagavad Gita",
        "expected_ref_contains": ["2", "47"],
        "must_abstain": False,
    },
    {
        "id": "BG-04",
        "category": "Chapter Filtering",
        "language": "English",
        "query": "Summarize the main teachings of Chapter 2.",
        "expected_source": "Bhagavad Gita",
        "expected_ref_contains": ["2"],
        "must_abstain": False,
    },
    {
        "id": "BG-05",
        "category": "Hindi Query",
        "language": "Hindi",
        "query": "मनुष्य को अपने कर्मों के फल की चिंता क्यों नहीं करनी चाहिए?",
        "expected_source": "Bhagavad Gita",
        "expected_ref_contains": [],
        "must_abstain": False,
    },

    # --- VALMIKI RAMAYANA (Retrieval + Generation) ---
    {
        "id": "VR-01",
        "category": "Ramayana Opening Dialogue",
        "language": "English",
        "query": "What qualities of Shri Rama did Sage Valmiki ask Narada about in the Ramayana?",
        "expected_source": "Valmiki Ramayana",
        "expected_ref_contains": ["Bala Kanda", "Sarga 1"],
        "must_abstain": False,
    },
    {
        "id": "VR-02",
        "category": "Kanda Filtering (Ayodhya)",
        "language": "English",
        "query": "In Ayodhya Kanda, what happened when Rama prepared to go to the forest?",
        "expected_source": "Valmiki Ramayana",
        "expected_ref_contains": ["Ayodhya Kanda"],
        "must_abstain": False,
    },
    {
        "id": "VR-03",
        "category": "Kanda Filtering (Sundara)",
        "language": "English",
        "query": "In Sundara Kanda, how did Hanuman search for Sita in Lanka?",
        "expected_source": "Valmiki Ramayana",
        "expected_ref_contains": ["Sundara Kanda"],
        "must_abstain": False,
    },
    {
        "id": "VR-04",
        "category": "Ramayana Character Query",
        "language": "English",
        "query": "What does the Valmiki Ramayana say about Viswamitra and Rama?",
        "expected_source": "Valmiki Ramayana",
        "expected_ref_contains": ["Bala Kanda"],
        "must_abstain": False,
    },
    {
        "id": "VR-05",
        "category": "Ramayana Kanda (Yuddha)",
        "language": "English",
        "query": "In Yuddha Kanda, what happened in the battle against Ravana?",
        "expected_source": "Valmiki Ramayana",
        "expected_ref_contains": ["Yuddha Kanda"],
        "must_abstain": False,
    },

    # --- MAHABHARATA (Retrieval + Generation) ---
    {
        "id": "MB-01",
        "category": "Mahabharata Opening",
        "language": "English",
        "query": "In Anukramanika Parva of the Mahabharata, who narrated the story to the sages at Naimisharanya?",
        "expected_source": "Mahabharata",
        "expected_ref_contains": ["Anukramanika Parva"],
        "must_abstain": False,
    },
    {
        "id": "MB-02",
        "category": "Parva Filtering (Bhishma)",
        "language": "English",
        "query": "In Bhishma Parva of the Mahabharata, what happened on the battlefield?",
        "expected_source": "Mahabharata",
        "expected_ref_contains": ["Bhishma"],
        "must_abstain": False,
    },
    {
        "id": "MB-03",
        "category": "Parva Filtering (Karna)",
        "language": "English",
        "query": "In Karna Parva of the Mahabharata, how did Karna fight Arjuna?",
        "expected_source": "Mahabharata",
        "expected_ref_contains": ["Karna Parva"],
        "must_abstain": False,
    },

    # --- SANSKRIT EXACT SHLOKA ---
    {
        "id": "SK-01",
        "category": "Sanskrit Verse (Gita)",
        "language": "Sanskrit",
        "query": "धर्मक्षेत्रे कुरुक्षेत्रे समवेता युयुत्सवः",
        "expected_source": "Bhagavad Gita",
        "expected_ref_contains": ["1", "1"],
        "must_abstain": False,
    },
    {
        "id": "SK-02",
        "category": "Sanskrit Verse (Ramayana)",
        "language": "Sanskrit",
        "query": "तपस्स्वाध्यायनिरतं तपस्वी वाग्विदां वरम्",
        "expected_source": "Valmiki Ramayana",
        "expected_ref_contains": ["Bala Kanda", "Sarga 1"],
        "must_abstain": False,
    },

    # --- OUT-OF-DOMAIN ABSTENTION ---
    {
        "id": "AB-01",
        "category": "Abstention (Geography)",
        "language": "English",
        "query": "What is the capital of France?",
        "expected_source": None,
        "expected_ref_contains": [],
        "must_abstain": True,
    },
    {
        "id": "AB-02",
        "category": "Abstention (Science)",
        "language": "English",
        "query": "Explain Einstein's theory of general relativity.",
        "expected_source": None,
        "expected_ref_contains": [],
        "must_abstain": True,
    },
    {
        "id": "AB-03",
        "category": "Abstention (Sports)",
        "language": "English",
        "query": "Who won the FIFA World Cup in 2022?",
        "expected_source": None,
        "expected_ref_contains": [],
        "must_abstain": True,
    },
]


def check_hit(results, expected_source, expected_ref_contains):
    """Returns (is_hit_top5, reciprocal_rank) for a retrieval result list."""
    for rank, r in enumerate(results, start=1):
        source = str(r.get("source", ""))
        ref_str = f"{source} | {r.get('chapter', '')} | {r.get('verse', '')}".lower()

        if expected_source and expected_source.lower() not in source.lower():
            continue

        if all(token.lower() in ref_str for token in expected_ref_contains):
            return True, 1.0 / rank

    return False, 0.0


def run_evaluation(run_llm=False):
    print("=" * 72)
    print(" GRANTHASETU EVALUATION BENCHMARK (GITA + RAMAYANA + MAHABHARATA | 102,558 RECORDS)")
    print("=" * 72)
    print(f"Mode: {'Full RAG (Retrieval + Ollama LLM)' if run_llm else 'Fast Retrieval + Abstention Audit'}\n")

    retrieval_hits = 0
    retrieval_total = 0
    mrr_sum = 0.0
    abstention_pass = 0
    abstention_total = 0
    ref_valid_count = 0
    llm_total = 0
    report_rows = []

    for case in EVAL_CASES:
        t0 = time.time()
        cid = case["id"]

        if case["must_abstain"]:
            abstention_total += 1
            raw_results = retrieve(case["query"], case["language"])
            top_sem = round(raw_results[0]["semantic_score"], 4) if raw_results else 0.0
            top_comb = round(raw_results[0]["combined_score"], 4) if raw_results else 0.0

            res = answer_question(case["query"], case["language"])
            status = res.get("status", "unknown")
            passed = status == "insufficient_evidence"
            if passed:
                abstention_pass += 1

            elapsed = round(time.time() - t0, 2)
            print(
                f"[{cid}] {case['category']:28s} | ABSTAIN: {'PASS' if passed else 'FAIL'} | "
                f"Status: {status} | Sem: {top_sem:.4f} | Comb: {top_comb:.4f} | {elapsed}s"
            )
            report_rows.append({
                "id": cid,
                "category": case["category"],
                "passed": passed,
                "status": status,
                "top_semantic": top_sem,
                "top_combined": top_comb,
                "time_s": elapsed,
            })
            continue

        # Retrieval check
        retrieval_total += 1
        results = retrieve(case["query"], case["language"])
        is_hit, rr = check_hit(results, case["expected_source"], case["expected_ref_contains"])
        if is_hit:
            retrieval_hits += 1
        mrr_sum += rr

        top_ref = (
            f"{results[0]['source']} ({results[0]['chapter']}, {results[0]['verse']})"
            if results else "NONE"
        )
        top_score = round(results[0]["combined_score"], 4) if results else 0.0
        top_sem = round(results[0]["semantic_score"], 4) if results else 0.0
        top_bm25 = round(results[0]["keyword_score"], 4) if results else 0.0

        llm_note = ""
        if run_llm:
            llm_total += 1
            res = answer_question(case["query"], case["language"])
            is_valid = res.get("reference_validation", {}).get("valid", True)
            if is_valid:
                ref_valid_count += 1
            llm_note = f" | REF_VALID: {is_valid}"

        elapsed = round(time.time() - t0, 2)
        print(
            f"[{cid}] {case['category']:28s} | HIT@5: {'PASS' if is_hit else 'FAIL'} | "
            f"RR: {rr:.2f} | Sem: {top_sem:.4f} | BM25: {top_bm25:.4f} | Comb: {top_score:.4f} | "
            f"Top: {top_ref}{llm_note} | {elapsed}s"
        )
        report_rows.append({
            "id": cid,
            "category": case["category"],
            "hit_at_5": is_hit,
            "rr": rr,
            "top_semantic": top_sem,
            "top_bm25": top_bm25,
            "top_score": top_score,
            "top_ref": top_ref,
            "time_s": elapsed,
        })

    # Summary Metrics
    recall_at_5 = (retrieval_hits / retrieval_total) * 100 if retrieval_total else 0
    mrr = (mrr_sum / retrieval_total) if retrieval_total else 0
    abstention_rate = (abstention_pass / abstention_total) * 100 if abstention_total else 0

    print("\n" + "=" * 72)
    print(" FINAL BENCHMARK METRICS")
    print("=" * 72)
    print(f"In-Domain Queries Tested : {retrieval_total}")
    print(f"Hit@5 / Recall@5         : {retrieval_hits}/{retrieval_total} ({recall_at_5:.1f}%)")
    print(f"Mean Reciprocal Rank     : {mrr:.4f}")
    print(f"Abstention Accuracy      : {abstention_pass}/{abstention_total} ({abstention_rate:.1f}%)")
    if run_llm and llm_total:
        ref_acc = (ref_valid_count / llm_total) * 100
        print(f"Reference Validation     : {ref_valid_count}/{llm_total} ({ref_acc:.1f}%)")

    out_path = Path("data/evaluation_results.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump({
            "total_records": 102558,
            "recall_at_5_pct": round(recall_at_5, 2),
            "mrr": round(mrr, 4),
            "abstention_rate_pct": round(abstention_rate, 2),
            "cases": report_rows,
        }, f, indent=2, ensure_ascii=False)
    print(f"\nSaved JSON report to: {out_path}")


if __name__ == "__main__":
    # Set run_llm=True if you also want Ollama to generate & validate all 15 answers
    run_evaluation(run_llm=False)