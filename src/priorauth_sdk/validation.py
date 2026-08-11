"""Focused structural checks for PAS Claim and ClaimResponse resources."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from .constants import REVIEW_ACTION_CODE_URL, REVIEW_ACTION_URL, SUPPORTED_REVIEW_ACTIONS
from .models import FHIRModel, ValidationIssue, ValidationReport


def _mapping(value: Mapping[str, Any] | FHIRModel) -> dict[str, Any] | None:
    if isinstance(value, FHIRModel):
        return value.to_fhir_dict()
    if isinstance(value, Mapping):
        return dict(value)
    return None


def _issue(code: str, path: str, message: str) -> ValidationIssue:
    return ValidationIssue(code=code, path=path, message=message)


def _non_empty_list(value: Any) -> bool:
    return isinstance(value, (list, tuple)) and bool(value)


def _coding_code(concept: Any) -> str | None:
    if not isinstance(concept, Mapping):
        return None
    coding = concept.get("coding")
    if not isinstance(coding, (list, tuple)) or not coding:
        return None
    first_coding = coding[0]
    if not isinstance(first_coding, Mapping):
        return None
    code = first_coding.get("code")
    return code if isinstance(code, str) else None


def _review_action(item: Mapping[str, Any]) -> tuple[str | None, bool]:
    """Return the first review action and whether a coded reason is present."""

    for adjudication in item.get("adjudication", []):
        if not isinstance(adjudication, Mapping):
            continue
        for extension in adjudication.get("extension", []):
            if not isinstance(extension, Mapping):
                continue
            if extension.get("url") == REVIEW_ACTION_CODE_URL:
                return _coding_code(extension.get("valueCodeableConcept")), False
            if extension.get("url") != REVIEW_ACTION_URL:
                continue
            action_code: str | None = None
            has_reason = False
            for child in extension.get("extension", []):
                if not isinstance(child, Mapping):
                    continue
                if child.get("url") == REVIEW_ACTION_CODE_URL:
                    action_code = _coding_code(child.get("valueCodeableConcept"))
                elif child.get("url") == "reasonCode":
                    has_reason = _coding_code(child.get("valueCodeableConcept")) is not None
            if action_code is not None:
                return action_code, has_reason
    return None, False


def validate_pas_claim(value: Mapping[str, Any] | FHIRModel) -> ValidationReport:
    """Check the focused Claim subset; this is not full IG validation."""

    claim = _mapping(value)
    if claim is None:
        issue = _issue("invalid_type", "$", "expected a mapping or FHIRModel")
        return ValidationReport(valid=False, issues=(issue,))

    issues: list[ValidationIssue] = []
    required = {
        "identifier": "Claim requires at least one business identifier",
        "type": "Claim.type is required",
        "patient": "Claim.patient is required",
        "created": "Claim.created is required",
        "insurer": "Claim.insurer is required",
        "provider": "Claim.provider is required",
        "priority": "Claim.priority is required",
        "insurance": "Claim.insurance requires focal coverage",
        "item": "Claim requires at least one requested item",
    }
    if claim.get("resourceType") != "Claim":
        issues.append(_issue("resource_type", "resourceType", "must be Claim"))
    if claim.get("use") != "preauthorization":
        issues.append(_issue("claim_use", "use", "must be preauthorization"))
    for field, message in required.items():
        value_at_field = claim.get(field)
        missing = value_at_field is None or (
            field in {"identifier", "insurance", "item"} and not _non_empty_list(value_at_field)
        )
        if missing:
            issues.append(_issue(f"missing_{field}", field, message))

    priority = _coding_code(claim.get("priority"))
    if claim.get("priority") is not None and priority not in {"normal", "stat"}:
        issues.append(_issue("invalid_priority", "priority", "must contain normal or stat coding"))

    supporting_info = claim.get("supportingInfo", [])
    supporting_sequences = {
        item.get("sequence")
        for item in supporting_info
        if isinstance(item, Mapping) and isinstance(item.get("sequence"), int)
    }
    for index, item in enumerate(claim.get("item", [])):
        if not isinstance(item, Mapping):
            issues.append(_issue("invalid_item", f"item[{index}]", "must be an object"))
            continue
        for field in ("sequence", "productOrService", "quantity"):
            if item.get(field) is None:
                issues.append(
                    _issue(
                        f"missing_item_{field}",
                        f"item[{index}].{field}",
                        f"item.{field} is required",
                    )
                )
        for sequence in item.get("supportingInfoSequence", []):
            if sequence not in supporting_sequences:
                issues.append(
                    _issue(
                        "unresolved_supporting_info",
                        f"item[{index}].supportingInfoSequence",
                        f"sequence {sequence!r} does not resolve to supportingInfo",
                    )
                )

    return ValidationReport(valid=not issues, issues=tuple(issues))


def validate_pas_claim_response(value: Mapping[str, Any] | FHIRModel) -> ValidationReport:
    """Check the focused ClaimResponse subset; this is not full IG validation."""

    response = _mapping(value)
    if response is None:
        issue = _issue("invalid_type", "$", "expected a mapping or FHIRModel")
        return ValidationReport(valid=False, issues=(issue,))

    issues: list[ValidationIssue] = []
    if response.get("resourceType") != "ClaimResponse":
        issues.append(_issue("resource_type", "resourceType", "must be ClaimResponse"))
    if response.get("use") != "preauthorization":
        issues.append(_issue("response_use", "use", "must be preauthorization"))
    for field in ("status", "type", "patient", "created", "insurer", "outcome"):
        if response.get(field) is None:
            issues.append(_issue(f"missing_{field}", field, f"ClaimResponse.{field} is required"))

    outcome = response.get("outcome")
    if outcome not in {None, "complete", "partial", "error"}:
        issues.append(
            _issue("invalid_outcome", "outcome", "must be complete, partial, or error")
        )

    items = response.get("item", [])
    if outcome != "error" and not _non_empty_list(items):
        issues.append(_issue("missing_item", "item", "decision response requires an item"))
    for index, item in enumerate(items):
        if not isinstance(item, Mapping):
            issues.append(_issue("invalid_item", f"item[{index}]", "must be an object"))
            continue
        if not isinstance(item.get("itemSequence"), int):
            issues.append(
                _issue(
                    "missing_item_sequence",
                    f"item[{index}].itemSequence",
                    "itemSequence is required",
                )
            )
        action, has_reason = _review_action(item)
        if action is None:
            issues.append(
                _issue(
                    "missing_review_action",
                    f"item[{index}].adjudication",
                    "PAS reviewActionCode is required",
                )
            )
        elif action not in SUPPORTED_REVIEW_ACTIONS:
            issues.append(
                _issue(
                    "unsupported_review_action",
                    f"item[{index}].adjudication",
                    f"review action {action!r} is not supported",
                )
            )
        elif action == "A3" and not has_reason:
            issues.append(
                _issue(
                    "missing_denial_reason",
                    f"item[{index}].adjudication",
                    "denied item requires a coded reasonCode",
                )
            )

    return ValidationReport(valid=not issues, issues=tuple(issues))

