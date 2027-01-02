"""Send 30+ requests to a running API; deliberately inject errors and OOV drift."""
import argparse
import json
import time
import uuid
from pathlib import Path

import requests

from app.core.config import ROOT


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://127.0.0.1:8000")
    parser.add_argument("--requests", type=int, default=36)
    args = parser.parse_args()
    if args.requests < 30:
        parser.error("At least 30 requests are required")
    endpoint = args.base_url.rstrip("/") + "/ai/predict"
    ordinary = [
        "Where is my order?", "My delivery is late", "I want to cancel my order", "How can I return this item?",
        "When will my refund arrive?", "My item arrived broken", "Do you sell gift cards?", "Mera parcel kahan hai?",
    ]
    results = []
    for index in range(args.requests):
        drift_phase = index >= args.requests - 12
        invalid_phase = index in {5, 17, 29}
        if invalid_phase:
            body = {"text": "x", "model_version": "9.9.9"}
        elif drift_phase:
            body = {"text": f"zxqv quux blorpt token_{index} uncommon_xyz", "model_version": "1.1.0"}
        else:
            body = {"text": ordinary[index % len(ordinary)], "model_version": "1.0.0" if index % 2 == 0 else "1.1.0"}
        started = time.perf_counter()
        response = requests.post(endpoint, json=body, headers={"X-Request-ID": f"sim-{index:03d}-{uuid.uuid4().hex[:8]}"}, timeout=15)
        results.append({"index": index, "status_code": response.status_code, "latency_ms": (time.perf_counter() - started) * 1000, "drift_phase": drift_phase, "error_injected": invalid_phase, "model_version": response.headers.get("X-Model-Version")})

    report_response = requests.get(args.base_url.rstrip("/") + "/monitoring/summary", timeout=10)
    report_response.raise_for_status()
    summary = report_response.json()
    output = {
        "request_count": len(results),
        "injected_invalid_count": sum(r["error_injected"] for r in results),
        "injected_drift_count": sum(r["drift_phase"] for r in results),
        "api_summary": summary,
        "request_statuses": {str(code): sum(1 for r in results if r["status_code"] == code) for code in sorted({r["status_code"] for r in results})},
        "alerts_triggered": summary["alerts"],
        "samples": results,
        "note": "Simulation makes real HTTP requests to local FastAPI. Invalid payloads and out-of-vocabulary strings are deliberately included; this is a demo alert, not a production incident.",
    }
    target = ROOT / "evaluation" / "monitoring_simulation.json"
    target.write_text(json.dumps(output, indent=2), encoding="utf-8")
    print(json.dumps({key: value for key, value in output.items() if key != "samples"}, indent=2))
    if summary["sample_count"] < 30:
        raise SystemExit("monitoring service returned fewer than 30 samples")


if __name__ == "__main__":
    main()
