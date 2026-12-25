"""Measure whether top-k retrieval includes the expected synthetic policy source."""
import json
from pathlib import Path

import pandas as pd
from app.rag.retriever import PolicyRetriever

ROOT = Path(__file__).resolve().parents[1]


def main():
    cases = pd.read_csv(ROOT / "evaluation" / "rag_cases.csv")
    retriever = PolicyRetriever()
    results = []
    for row in cases.itertuples(index=False):
        sources = retriever.retrieve(row.query, top_k=3)
        top_sources = [item["source"] for item in sources]
        results.append({"query": row.query, "expected_source": row.expected_source, "retrieved_sources": top_sources, "hit_top_1": bool(top_sources and top_sources[0] == row.expected_source), "hit_top_3": row.expected_source in top_sources})
    report = {"case_count": len(results), "top_1_source_accuracy": sum(r["hit_top_1"] for r in results) / len(results), "top_3_source_recall": sum(r["hit_top_3"] for r in results) / len(results), "retrieval_mode": retriever.mode, "cases": results, "note": "Synthetic query/source matching evaluates retrieval only; it is not answer correctness or semantic groundedness."}
    (ROOT / "evaluation" / "rag_results.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
