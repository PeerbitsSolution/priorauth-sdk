from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).parents[1]


def run_example(name: str) -> dict[str, Any]:
    completed = subprocess.run(
        [sys.executable, ROOT / "examples" / name],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    return json.loads(completed.stdout)


def test_submit_example_builds_claim_first() -> None:
    bundle = run_example("build_submit_bundle.py")
    assert bundle["resourceType"] == "Bundle"
    assert bundle["entry"][0]["resource"]["use"] == "preauthorization"


def test_inquiry_example_uses_inquiry_profile() -> None:
    bundle = run_example("build_inquiry_bundle.py")
    profile = bundle["entry"][0]["resource"]["meta"]["profile"][0]
    assert profile.endswith("/profile-claim-inquiry")


def test_parse_example_returns_denied_outcome() -> None:
    outcome = run_example("parse_response.py")
    assert outcome["status"] == "denied"
    assert outcome["denial_reason"]["coding"][0]["code"] == "SYNTHETIC-REASON"


def test_validation_example_reports_missing_priority() -> None:
    report = run_example("validate_claim.py")
    assert report["valid"] is False
    assert report["issues"][0]["code"] == "missing_priority"
