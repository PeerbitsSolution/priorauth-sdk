"""Validate a synthetic invalid Claim and print structured issues."""

from __future__ import annotations

import json
from pathlib import Path

from priorauth_sdk import validate_pas_claim


def main() -> None:
    fixture = Path(__file__).parents[1] / "fixtures/invalid/claim-missing-priority.json"
    claim = json.loads(fixture.read_text(encoding="utf-8"))
    report = validate_pas_claim(claim)
    print(json.dumps(report.to_fhir_dict(), indent=2))


if __name__ == "__main__":
    main()
