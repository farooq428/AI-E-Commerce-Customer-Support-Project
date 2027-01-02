"""Fail-closed release gate; rejected candidates never replace the active model."""
import argparse
import json
from pathlib import Path

from app.core.config import ROOT
from app.release.registry import BASELINE_VERSION, CANDIDATE_VERSION, active_release, set_active

THRESHOLDS_PATH = ROOT / "evaluation" / "release_thresholds.json"
RESULTS_PATH = ROOT / "evaluation" / "results.json"
GATE_PATH = ROOT / "evaluation" / "release_gate.json"


def evaluate_candidate() -> dict:
    thresholds = json.loads(THRESHOLDS_PATH.read_text(encoding="utf-8"))
    report = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
    checks = {
        "minimum_golden_cases": report["golden_count"] >= thresholds["golden_cases_min"],
        "intent_accuracy": report["intent_accuracy"] >= thresholds["intent_accuracy_min"],
        "intent_macro_f1": report["intent_macro_f1"] >= thresholds["intent_macro_f1_min"],
        "sentiment_accuracy": report["sentiment_accuracy"] >= thresholds["sentiment_accuracy_min"],
        "critical_escalation": report["critical_escalation_accuracy"] >= 1.0 and report["critical_escalation_count"] >= thresholds["critical_cases_min"],
    }
    passed = all(checks.values())
    active = active_release()["active_model_version"]
    if passed:
        set_active(CANDIDATE_VERSION, "candidate passed all release thresholds")
        action = "promoted"
    else:
        # Fail closed: do not modify an already active baseline/candidate model.
        action = "blocked; active version unchanged"
    result = {
        "candidate_version": CANDIDATE_VERSION,
        "baseline_version": BASELINE_VERSION,
        "checks": checks,
        "thresholds": thresholds,
        "observed": {"golden_count": report["golden_count"], "intent_accuracy": report["intent_accuracy"], "intent_macro_f1": report["intent_macro_f1"], "sentiment_accuracy": report["sentiment_accuracy"], "critical_escalation_accuracy": report["critical_escalation_accuracy"]},
        "passed": passed,
        "action": action,
        "active_version_before": active,
        "active_version_after": active_release()["active_model_version"],
    }
    GATE_PATH.write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--expect-blocked", action="store_true", help="Demo/CI mode: return success only when the intentionally weak candidate is blocked")
    args = parser.parse_args()
    result = evaluate_candidate()
    print(json.dumps(result, indent=2))
    if args.expect_blocked:
        raise SystemExit(0 if not result["passed"] and result["active_version_after"] == BASELINE_VERSION else 2)
    raise SystemExit(0 if result["passed"] else 1)


if __name__ == "__main__":
    main()
