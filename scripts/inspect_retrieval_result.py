
import sys
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from unified_multilingual_search import retrieve
from hindi_concept_reranking import rerank_results

query = "What does the Gita teach about performing actions without attachment?"
language = "English"

print("\n1. RUNNING BASE RETRIEVAL")

base_results = retrieve(query, language)

print("Result type:", type(base_results))
print("Number of results:", len(base_results))

if base_results:
    print("\nFIRST BASE RESULT:")
    print(json.dumps(base_results[0], ensure_ascii=False, indent=2, default=str))

print("\n2. RUNNING CONCEPT-AWARE RERANKING")

reranked_results = rerank_results(
    query,
    language,
    base_results
)

print("Result type:", type(reranked_results))
print("Number of results:", len(reranked_results))

if reranked_results:
    print("\nFIRST RERANKED RESULT:")
    print(json.dumps(reranked_results[0], ensure_ascii=False, indent=2, default=str))

print("\nINSPECTION COMPLETED")
