"""Parse a synthetic denied ClaimResponse and print the simplified result."""

from __future__ import annotations

import json
from pathlib import Path

from priorauth_sdk import parse_claim_response


def main() -> None:
    fixture = Path(__file__).parents[1] / "fixtures/valid/claimresponse-denied.json"
    response = json.loads(fixture.read_text(encoding="utf-8"))
    outcome = parse_claim_response(response)
    print(json.dumps(outcome.to_fhir_dict(), indent=2))


if __name__ == "__main__":
    main()
