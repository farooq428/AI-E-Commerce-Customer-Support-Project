import json
from pathlib import Path
from typing import Any

from app.core.config import ROOT

REGISTRY_PATH = ROOT / "app" / "release" / "active_version.json"
BASELINE_VERSION = "1.0.0"
CANDIDATE_VERSION = "1.1.0"


def active_release() -> dict[str, Any]:
    if not REGISTRY_PATH.exists():
        set_active(BASELINE_VERSION, reason="default baseline")
    return json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))


def set_active(version: str, reason: str) -> dict[str, Any]:
    if version not in {BASELINE_VERSION, CANDIDATE_VERSION}:
        raise ValueError(f"Unknown release version: {version}")
    payload = {"active_model_version": version, "reason": reason}
    REGISTRY_PATH.parent.mkdir(parents=True, exist_ok=True)
    REGISTRY_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return payload


def is_candidate(version: str) -> bool:
    return version == CANDIDATE_VERSION
