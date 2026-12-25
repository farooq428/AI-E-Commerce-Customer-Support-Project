"""Benchmark local offline support processing only; no network LLM calls."""
import json
import statistics
import tempfile
import time
from pathlib import Path

from app.db.database import Database
from app.services.support import SupportService

ROOT = Path(__file__).resolve().parents[1]
MESSAGES = [
    "What is the return policy?", "Refund kab ayega?", "My parcel is late", "Mujhe damaged item mila",
    "Can I cancel my order?", "How does delivery work?", "Mera order kahan hai?", "I was charged twice",
]


def percentile(values, percentile_value):
    ordered = sorted(values)
    index = min(len(ordered) - 1, max(0, round((percentile_value / 100) * (len(ordered) - 1))))
    return ordered[index]


def main():
    with tempfile.TemporaryDirectory() as temp_dir:
        db = Database(Path(temp_dir) / "benchmark.sqlite3")
        db.initialize()
        service = SupportService(db=db)
        for message in MESSAGES:
            service.process(message)  # warm up
        samples = []
        for i in range(10):
            for message in MESSAGES:
                started = time.perf_counter()
                service.process(message)
                samples.append((time.perf_counter() - started) * 1000)
    result = {"mode": "local-offline", "sample_count": len(samples), "p50_ms": round(statistics.median(samples), 3), "p95_ms": round(percentile(samples, 95), 3), "max_ms": round(max(samples), 3), "target_8s_met": percentile(samples, 95) <= 8000, "note": "Single-machine in-process SupportService benchmark; excludes HTTP/UI, model download, and hosted LLM latency. Not a production load test."}
    (ROOT / "evaluation" / "performance_results.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
