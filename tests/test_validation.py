from __future__ import annotations

from typing import Any

from conftest import load_fixture
from priorauth_sdk import PriorAuthRequest, build_prior_auth_submit_bundle
from priorauth_sdk.validation import validate_pas_claim, validate_pas_claim_response


def test_valid_built_claim_passes_focused_validation(
    submit_request_data: dict[str, Any],
) -> None:
    bundle = build_prior_auth_submit_bundle(PriorAuthRequest.model_validate(submit_request_data))
    report = validate_pas_claim(bundle.entry[0].resource)

    assert report.valid
    assert report.issues == ()


def test_missing_priority_has_specific_issue() -> None:
    report = validate_pas_claim(load_fixture("invalid/claim-missing-priority.json"))

    assert not report.valid
    assert [(issue.code, issue.path) for issue in report.issues] == [
        ("missing_priority", "priority")
    ]


def test_denied_response_requires_coded_reason() -> None:
    response = load_fixture("valid/claimresponse-denied.json")
    response["item"][0]["adjudication"][0]["extension"][0]["extension"] = response[
        "item"
    ][0]["adjudication"][0]["extension"][0]["extension"][:1]

    report = validate_pas_claim_response(response)

    assert not report.valid
    assert any(issue.code == "missing_denial_reason" for issue in report.issues)


def test_response_with_unknown_action_is_rejected() -> None:
    response = load_fixture("valid/claimresponse-approved.json")
    response["item"][0]["adjudication"][0]["extension"][0]["extension"][1][
        "valueCodeableConcept"
    ]["coding"][0]["code"] = "ZZ"

    report = validate_pas_claim_response(response)

    assert any(issue.code == "unsupported_review_action" for issue in report.issues)

