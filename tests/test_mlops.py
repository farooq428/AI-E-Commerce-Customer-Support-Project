import json
from pathlib import Path
from types import SimpleNamespace

from fastapi.testclient import TestClient
from app.api.main import app
from app.monitoring.telemetry import RequestSample, Telemetry
import scripts.release_gate as gate


def test_ai_baseline_candidate_and_invalid_requests(monkeypatch):
    monkeypatch.setattr("app.api.main.get_settings", lambda: SimpleNamespace(admin_token="test-admin-token", allow_unauthenticated_admin=False))
    with TestClient(app) as client:
        health = client.get("/health")
        assert health.status_code == 200
        assert health.json()["active_model_version"] == "1.0.0"
        base_headers = {"X-Request-ID": "test-baseline-version"}
        baseline = client.post("/ai/predict", headers=base_headers, json={"text": "Order ka status btao", "model_version": "1.0.0"})
        candidate = client.post("/ai/predict", headers={"X-Request-ID": "test-candidate-version"}, json={"text": "Order ka status btao", "model_version": "1.1.0"})
        assert baseline.status_code == 200 and baseline.json()["model_version"] == "1.0.0"
        assert candidate.status_code == 200 and candidate.json()["model_version"] == "1.1.0"
        assert baseline.headers["x-request-id"] == base_headers["X-Request-ID"]
        invalid = client.post("/ai/predict", json={"text": "x", "model_version": "1.1.0"})
        unsupported = client.post("/ai/predict", json={"text": "hello there", "model_version": "99.0.0"})
        assert invalid.status_code == 422
        assert unsupported.status_code == 422
        summary = client.get("/monitoring/summary", headers={"X-Admin-Token": "test-admin-token"})
        assert summary.status_code == 200
        assert summary.json()["sample_count"] >= 4


def test_telemetry_alerts_on_error_latency_and_drift():
    monitor = Telemetry()
    for i in range(30):
        monitor.record(RequestSample(str(i), "1.0.0", 422 if i < 3 else 200, 9000 if i >= 28 else 20, .8 if i >= 15 else .02))
    report = monitor.report(error_threshold=.05, p95_threshold_ms=8000, drift_threshold=.30)
    names = {alert["metric"] for alert in report["alerts"]}
    assert report["sample_count"] == 30
    assert report["error_rate"] == .1
    assert report["p95_latency_ms"] == 9000
    assert {"error_rate", "p95_latency_ms", "input_drift"}.issubset(names)


def test_release_gate_blocks_bad_candidate_and_preserves_baseline(tmp_path, monkeypatch):
    thresholds = tmp_path / "thresholds.json"
    results = tmp_path / "results.json"
    output = tmp_path / "gate.json"
    thresholds.write_text(json.dumps({"intent_accuracy_min": .9, "intent_macro_f1_min": .85, "sentiment_accuracy_min": .8, "golden_cases_min": 20, "critical_cases_min": 4}), encoding="utf-8")
    results.write_text(json.dumps({"golden_count": 28, "intent_accuracy": .5, "intent_macro_f1": .4, "sentiment_accuracy": .6, "critical_escalation_accuracy": 1.0, "critical_escalation_count": 4}), encoding="utf-8")
    monkeypatch.setattr(gate, "THRESHOLDS_PATH", thresholds)
    monkeypatch.setattr(gate, "RESULTS_PATH", results)
    monkeypatch.setattr(gate, "GATE_PATH", output)
    monkeypatch.setattr(gate, "active_release", lambda: {"active_model_version": "1.0.0"})
    monkeypatch.setattr(gate, "set_active", lambda version, reason: (_ for _ in ()).throw(AssertionError("failed candidate must not promote")))
    report = gate.evaluate_candidate()
    assert report["passed"] is False
    assert report["active_version_after"] == "1.0.0"
    assert json.loads(output.read_text(encoding="utf-8"))["action"] == "blocked; active version unchanged"
