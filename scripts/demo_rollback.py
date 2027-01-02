"""Simulate a bad candidate activation, roll it back, and verify recovery via health."""
import json
from pathlib import Path

import requests

from app.core.config import ROOT
from app.release.registry import BASELINE_VERSION, CANDIDATE_VERSION, active_release, set_active


def main():
    url = "http://127.0.0.1:8000/health"
    initial = requests.get(url, timeout=5).json()
    before = initial["active_model_version"]
    # Simulate an operator accidentally activating an unqualified model.
    set_active(CANDIDATE_VERSION, "demonstration-only simulated bad deployment")
    bad_health = requests.get(url, timeout=5).json()
    bad_visible = bad_health["active_model_version"] == CANDIDATE_VERSION
    rollback = set_active(BASELINE_VERSION, "demo rollback after candidate health check")
    recovered_health = requests.get(url, timeout=5).json()
    recovered = recovered_health["active_model_version"] == BASELINE_VERSION
    report = {"initial_version": before, "simulated_bad_version": bad_health["active_model_version"], "rollback_version": rollback["active_model_version"], "recovery_health_check": recovered_health["status"], "bad_activation_observed": bad_visible, "recovery_verified": recovered}
    target = ROOT / "evaluation" / "rollback_report.json"
    target.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    if not bad_visible or not recovered:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
