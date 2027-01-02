"""Roll the active model pointer back to the known baseline semantic version."""
import json
from pathlib import Path

from app.core.config import ROOT
from app.release.registry import BASELINE_VERSION, active_release, set_active


def main():
    before = active_release()["active_model_version"]
    after = set_active(BASELINE_VERSION, "rollback command restored known-good baseline")
    report = {"action": "rollback", "version_before": before, "version_after": after["active_model_version"], "recovered": after["active_model_version"] == BASELINE_VERSION}
    target = ROOT / "evaluation" / "rollback_report.json"
    target.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    raise SystemExit(0 if report["recovered"] else 1)


if __name__ == "__main__":
    main()
