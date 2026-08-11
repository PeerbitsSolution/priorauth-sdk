from __future__ import annotations

from typing import Any

import pytest

from conftest import load_fixture
from priorauth_sdk import AuthorizationStatus, PriorAuthParseError, parse_claim_response


@pytest.mark.parametrize(
    ("fixture", "expected"),
    [
        ("claimresponse-approved.json", AuthorizationStatus.APPROVED),
        ("claimresponse-denied.json", AuthorizationStatus.DENIED),
        ("claimresponse-pended.json", AuthorizationStatus.PENDED),
        ("claimresponse-partial.json", AuthorizationStatus.PARTIAL),
    ],
)
def test_parses_typed_outcomes(fixture: str, expected: AuthorizationStatus) -> None:
    outcome = parse_claim_response(load_fixture(f"valid/{fixture}"))

    assert outcome.status is expected


def test_denial_preserves_coded_reason() -> None:
    outcome = parse_claim_response(load_fixture("valid/claimresponse-denied.json"))

    assert outcome.denial_reason is not None
    assert outcome.denial_reason.coding[0].code == "SYNTHETIC-REASON"


def test_approved_response_preserves_authorization_number() -> None:
    outcome = parse_claim_response(load_fixture("valid/claimresponse-approved.json"))

    assert outcome.items[0].authorization_number == "SYNTHETIC-AUTHORIZATION"


def test_parses_response_bundle_and_inquiry_parameters() -> None:
    response = load_fixture("valid/claimresponse-approved.json")
    bundle: dict[str, Any] = {
        "resourceType": "Bundle",
        "entry": [{"fullUrl": "urn:uuid:response", "resource": response}],
    }
    parameters = {
        "resourceType": "Parameters",
        "parameter": [{"name": "responseBundle", "resource": bundle}],
    }

    assert parse_claim_response(bundle).status is AuthorizationStatus.APPROVED
    assert parse_claim_response(parameters).status is AuthorizationStatus.APPROVED


def test_malformed_response_has_clear_parse_error() -> None:
    response = load_fixture("valid/claimresponse-approved.json")
    response["item"][0]["adjudication"] = []

    with pytest.raises(PriorAuthParseError, match="reviewActionCode"):
        parse_claim_response(response)

