"""Parse PAS review actions into application-friendly outcomes."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from .constants import REVIEW_ACTION_CODE_URL, REVIEW_ACTION_URL, SUPPORTED_REVIEW_ACTIONS
from .exceptions import PriorAuthParseError
from .models import (
    AdjudicationDetail,
    AuthorizationStatus,
    CodeableConcept,
    Coding,
    FHIRModel,
    PASClaimResponse,
    PriorAuthOutcome,
)
from .validation import validate_pas_claim_response


def _dict(value: Mapping[str, Any] | FHIRModel) -> dict[str, Any]:
    if isinstance(value, FHIRModel):
        return value.to_fhir_dict()
    if isinstance(value, Mapping):
        return dict(value)
    raise PriorAuthParseError("expected a ClaimResponse, Bundle, or Parameters mapping")


def _extract_claim_response(value: Mapping[str, Any] | FHIRModel) -> dict[str, Any]:
    resource = _dict(value)
    resource_type = resource.get("resourceType")
    if resource_type == "ClaimResponse":
        return resource
    if resource_type == "Bundle":
        for entry in resource.get("entry", []):
            if isinstance(entry, Mapping) and isinstance(entry.get("resource"), Mapping):
                candidate = entry["resource"]
                if candidate.get("resourceType") == "ClaimResponse":
                    return dict(candidate)
        raise PriorAuthParseError("Bundle does not contain a ClaimResponse")
    if resource_type == "Parameters":
        for parameter in resource.get("parameter", []):
            if not isinstance(parameter, Mapping):
                continue
            nested = parameter.get("resource")
            if isinstance(nested, Mapping):
                try:
                    return _extract_claim_response(nested)
                except PriorAuthParseError:
                    continue
        raise PriorAuthParseError("Parameters does not contain a ClaimResponse Bundle")
    raise PriorAuthParseError(
        f"expected ClaimResponse, Bundle, or Parameters; found {resource_type!r}"
    )


def _concept(value: Any, field: str) -> CodeableConcept:
    try:
        return CodeableConcept.model_validate(value)
    except ValueError as error:
        raise PriorAuthParseError(f"invalid coded concept at {field}: {error}") from error


def _review_details(
    item: Mapping[str, Any],
    index: int,
) -> tuple[Coding, tuple[CodeableConcept, ...], str | None]:
    action_concept: CodeableConcept | None = None
    reasons: list[CodeableConcept] = []
    authorization_number: str | None = None

    for adjudication in item.get("adjudication", []):
        if not isinstance(adjudication, Mapping):
            continue
        for extension in adjudication.get("extension", []):
            if not isinstance(extension, Mapping):
                continue
            if extension.get("url") == REVIEW_ACTION_CODE_URL:
                action_concept = _concept(
                    extension.get("valueCodeableConcept"),
                    f"item[{index}].adjudication.reviewActionCode",
                )
                continue
            if extension.get("url") != REVIEW_ACTION_URL:
                continue
            for child in extension.get("extension", []):
                if not isinstance(child, Mapping):
                    continue
                if child.get("url") == REVIEW_ACTION_CODE_URL:
                    action_concept = _concept(
                        child.get("valueCodeableConcept"),
                        f"item[{index}].adjudication.reviewActionCode",
                    )
                elif child.get("url") == "reasonCode":
                    reasons.append(
                        _concept(
                            child.get("valueCodeableConcept"),
                            f"item[{index}].adjudication.reasonCode",
                        )
                    )
                elif child.get("url") == "number" and isinstance(child.get("valueString"), str):
                    authorization_number = child["valueString"]

    if action_concept is None:
        raise PriorAuthParseError(f"item[{index}] has no PAS reviewActionCode")
    action = action_concept.coding[0]
    return action, tuple(reasons), authorization_number


def parse_claim_response(
    response: PASClaimResponse | Mapping[str, Any],
) -> PriorAuthOutcome:
    """Parse a direct response, response Bundle, or inquiry Parameters resource."""

    claim_response = _extract_claim_response(response)
    report = validate_pas_claim_response(claim_response)
    if not report.valid:
        details = "; ".join(f"{issue.path}: {issue.message}" for issue in report.issues)
        raise PriorAuthParseError(details)
    if claim_response.get("outcome") == "error":
        raise PriorAuthParseError("ClaimResponse outcome is error, not an authorization decision")

    adjudications: list[AdjudicationDetail] = []
    denial_reason: CodeableConcept | None = None
    for index, item in enumerate(claim_response.get("item", [])):
        action, reasons, authorization_number = _review_details(item, index)
        status_value = SUPPORTED_REVIEW_ACTIONS.get(action.code)
        if status_value is None:
            raise PriorAuthParseError(f"unsupported PAS review action {action.code!r}")
        status = AuthorizationStatus(status_value)
        if status is AuthorizationStatus.DENIED and reasons and denial_reason is None:
            denial_reason = reasons[0]
        adjudications.append(
            AdjudicationDetail(
                item_sequence=item["itemSequence"],
                status=status,
                action=action,
                reasons=reasons,
                authorization_number=authorization_number,
            )
        )

    statuses = {item.status for item in adjudications}
    if claim_response.get("outcome") == "partial" or len(statuses) > 1:
        overall = AuthorizationStatus.PARTIAL
    else:
        overall = next(iter(statuses))
    return PriorAuthOutcome(
        status=overall,
        items=tuple(adjudications),
        denial_reason=denial_reason,
    )

