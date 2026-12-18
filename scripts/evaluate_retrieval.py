
import json
import io

from pathlib import Path
from contextlib import redirect_stdout

from reliable_retrieval import retrieve


ROOT = Path(__file__).resolve().parent.parent

EVALUATION_PATH = (
    ROOT / "data/processed/rag/retrieval_evaluation.json"
)


# ==========================================
# LOAD EVALUATION QUESTIONS
# ==========================================

with open(EVALUATION_PATH, encoding="utf-8") as file:
    test_cases = json.load(file)


# ==========================================
# EVALUATION METRICS
# ==========================================

total = len(test_cases)

top1_correct = 0
recall_at_5 = 0
reciprocal_rank_sum = 0

print("=" * 65)
print(" BHAGAVAD GITA RETRIEVAL EVALUATION")
print("=" * 65)

for number, case in enumerate(test_cases, 1):

    question = case["question"]

    expected = {
        tuple(reference)
        for reference in case["expected"]
    }

    # Suppress detailed retrieval output.
    with redirect_stdout(io.StringIO()):
        results = retrieve(question)

    retrieved = [
        (result["chapter"], result["verse"])
        for result in results
    ]

    first_relevant_rank = None

    for rank, reference in enumerate(retrieved, 1):

        if reference in expected:
            first_relevant_rank = rank
            break

    if retrieved and retrieved[0] in expected:
        top1_correct += 1

    if first_relevant_rank is not None:

        recall_at_5 += 1

        reciprocal_rank_sum += (
            1 / first_relevant_rank
        )

    status = (
        "PASS"
        if first_relevant_rank is not None
        else "MISS"
    )

    print(f"\nTest {number}: {status}")
    print("Question:", question)
    print("Expected:", sorted(expected))
    print("Retrieved:", retrieved)

    if first_relevant_rank:
        print("First relevant rank:", first_relevant_rank)
    else:
        print("First relevant rank: Not found")


# ==========================================
# FINAL METRICS
# ==========================================

top1_accuracy = top1_correct / total
recall_5 = recall_at_5 / total
mrr = reciprocal_rank_sum / total

print("\n" + "=" * 65)
print(" FINAL EVALUATION RESULTS")
print("=" * 65)

print(f"Total questions: {total}")

print(
    f"Top-1 Accuracy: {top1_accuracy:.2%}"
)

print(f"HitRate@5: {recall_5:.2%}")

print(
    f"Mean Reciprocal Rank (MRR): {mrr:.4f}"
)

print("=" * 65)
