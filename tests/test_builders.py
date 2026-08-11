from __future__ import annotations

from typing import Any

import pytest

from priorauth_sdk import (
    PriorAuthInquiryRequest,
    PriorAuthRequest,
    PriorAuthValidationError,
    build_prior_auth_inquiry_bundle,
    build_prior_auth_submit_bundle,
)
from priorauth_sdk.constants import (
    PAS_CLAIM_INQUIRY_PROFILE,
    PAS_CLAIM_PROFILE,
    PAS_INQUIRY_REQUEST_BUNDLE_PROFILE,
    PAS_REQUEST_BUNDLE_PROFILE,
)


def test_submit_builder_produces_self_contained_pas_bundle(
    submit_request_data: dict[str, Any],
) -> None:
    bundle = build_prior_auth_submit_bundle(PriorAuthRequest.model_validate(submit_request_data))
    data = bundle.to_fhir_dict()

    assert data["resourceType"] == "Bundle"
    assert data["type"] == "collection"
    assert data["meta"]["profile"] == [PAS_REQUEST_BUNDLE_PROFILE]
    claim = data["entry"][0]["resource"]
    assert claim["resourceType"] == "Claim"
    assert claim["meta"]["profile"] == [PAS_CLAIM_PROFILE]
    assert claim["use"] == "preauthorization"
    assert claim["priority"]["coding"][0]["code"] == "normal"
    assert claim["item"][0]["supportingInfoSequence"] == [1]
    assert len(data["entry"]) == 6


def test_inquiry_builder_uses_query_by_example_profiles(
    submit_request_data: dict[str, Any],
) -> None:
    inquiry_data = {
        key: value
        for key, value in submit_request_data.items()
        if key not in {"diagnoses", "supporting_info"}
    }
    inquiry_data["items"][0].pop("supporting_info_sequence")
    bundle = build_prior_auth_inquiry_bundle(
        PriorAuthInquiryRequest.model_validate(inquiry_data)
    ).to_fhir_dict()

    assert bundle["meta"]["profile"] == [PAS_INQUIRY_REQUEST_BUNDLE_PROFILE]
    assert bundle["entry"][0]["resource"]["meta"]["profile"] == [
        PAS_CLAIM_INQUIRY_PROFILE
    ]


def test_builder_rejects_unresolved_required_reference(
    submit_request_data: dict[str, Any],
) -> None:
    submit_request_data["patient_ref"] = {"reference": "urn:uuid:not-present"}
    request = PriorAuthRequest.model_validate(submit_request_data)

    with pytest.raises(PriorAuthValidationError) as captured:
        build_prior_auth_submit_bundle(request)

    assert any(issue.code == "unresolved_reference" for issue in captured.value.issues)


def test_builder_rejects_wrong_reference_resource_type(
    submit_request_data: dict[str, Any],
) -> None:
    submit_request_data["resources"][0]["resource"]["resourceType"] = "Organization"
    request = PriorAuthRequest.model_validate(submit_request_data)

    with pytest.raises(PriorAuthValidationError) as captured:
        build_prior_auth_submit_bundle(request)

    assert any(issue.code == "reference_type" for issue in captured.value.issues)

