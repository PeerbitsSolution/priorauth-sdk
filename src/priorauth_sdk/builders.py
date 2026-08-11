"""Builders for PAS submit and inquiry request Bundles."""

from __future__ import annotations

from typing import Any

from .constants import (
    PAS_CLAIM_INQUIRY_PROFILE,
    PAS_CLAIM_PROFILE,
    PAS_INQUIRY_REQUEST_BUNDLE_PROFILE,
    PAS_REQUEST_BUNDLE_PROFILE,
    PROCESS_PRIORITY_SYSTEM,
)
from .exceptions import PriorAuthValidationError
from .models import (
    BundleEntry,
    FHIRBundle,
    FHIRReference,
    PriorAuthInquiryRequest,
    PriorAuthRequest,
    ReferencedResource,
    ValidationIssue,
)
from .validation import validate_pas_claim


def _resource_aliases(entry: ReferencedResource) -> set[str]:
    aliases = {entry.full_url}
    resource_type = entry.resource.get("resourceType")
    resource_id = entry.resource.get("id")
    if isinstance(resource_type, str) and isinstance(resource_id, str):
        aliases.add(f"{resource_type}/{resource_id}")
    return aliases


def _resource_issues(
    claim_full_url: str,
    resources: tuple[ReferencedResource, ...],
    required: tuple[tuple[str, FHIRReference, set[str]], ...],
) -> tuple[ValidationIssue, ...]:
    issues: list[ValidationIssue] = []
    full_urls = [resource.full_url for resource in resources]
    if claim_full_url in full_urls:
        issues.append(
            ValidationIssue(
                code="duplicate_claim_full_url",
                path="claim_full_url",
                message="claim_full_url duplicates a supporting resource fullUrl",
            )
        )
    if len(full_urls) != len(set(full_urls)):
        issues.append(
            ValidationIssue(
                code="duplicate_full_url",
                path="resources",
                message="resource fullUrl values must be unique",
            )
        )

    index: dict[str, ReferencedResource] = {}
    for resource in resources:
        if resource.resource.get("resourceType") == "Claim":
            issues.append(
                ValidationIssue(
                    code="claim_in_resources",
                    path="resources",
                    message="resources must not contain a Claim; the builder creates it",
                )
            )
        for alias in _resource_aliases(resource):
            index[alias] = resource

    for path, reference, expected_types in required:
        resolved = index.get(reference.reference)
        if resolved is None:
            issues.append(
                ValidationIssue(
                    code="unresolved_reference",
                    path=path,
                    message=f"{reference.reference!r} is not present in resources",
                )
            )
            continue
        resource_type = resolved.resource.get("resourceType")
        if resource_type not in expected_types:
            expected = ", ".join(sorted(expected_types))
            issues.append(
                ValidationIssue(
                    code="reference_type",
                    path=path,
                    message=f"expected {expected}, found {resource_type!r}",
                )
            )
    return tuple(issues)


def _item(item: Any) -> dict[str, Any]:
    result: dict[str, Any] = {
        "sequence": item.sequence,
        "productOrService": item.product_or_service.to_fhir_dict(),
        "quantity": item.quantity.to_fhir_dict(),
    }
    if item.supporting_info_sequence:
        result["supportingInfoSequence"] = list(item.supporting_info_sequence)
    return result


def _base_claim(
    request: PriorAuthRequest | PriorAuthInquiryRequest,
    profile: str,
) -> dict[str, Any]:
    claim = dict(request.additional_claim_fields)
    claim.update(
        {
            "resourceType": "Claim",
            "meta": {"profile": [profile]},
            "identifier": [request.claim_identifier.to_fhir_dict()],
            "status": "active",
            "type": request.claim_type.to_fhir_dict(),
            "use": "preauthorization",
            "patient": request.patient_ref.to_fhir_dict(),
            "created": request.created.isoformat(),
            "insurer": request.insurer_ref.to_fhir_dict(),
            "provider": request.provider_ref.to_fhir_dict(),
            "priority": {
                "coding": [{"system": PROCESS_PRIORITY_SYSTEM, "code": request.priority}]
            },
            "insurance": [
                {"sequence": 1, "focal": True, "coverage": request.coverage_ref.to_fhir_dict()}
            ],
            "item": [_item(item) for item in request.items],
        }
    )
    return claim


def _build_bundle(
    request: PriorAuthRequest | PriorAuthInquiryRequest,
    claim: dict[str, Any],
    bundle_profile: str,
) -> FHIRBundle:
    required = (
        ("patient_ref", request.patient_ref, {"Patient"}),
        ("insurer_ref", request.insurer_ref, {"Organization"}),
        ("provider_ref", request.provider_ref, {"Organization", "PractitionerRole"}),
        ("coverage_ref", request.coverage_ref, {"Coverage"}),
    )
    issues = list(_resource_issues(request.claim_full_url, request.resources, required))
    claim_report = validate_pas_claim(claim)
    issues.extend(claim_report.issues)
    if issues:
        raise PriorAuthValidationError(tuple(issues))

    entries = [BundleEntry(fullUrl=request.claim_full_url, resource=claim)]
    entries.extend(
        BundleEntry(fullUrl=resource.full_url, resource=resource.resource)
        for resource in request.resources
    )
    return FHIRBundle(
        meta={"profile": [bundle_profile]},
        identifier=request.bundle_identifier,
        timestamp=request.created,
        entry=tuple(entries),
    )


def build_prior_auth_submit_bundle(request: PriorAuthRequest) -> FHIRBundle:
    """Build a self-contained Bundle for ``POST [base]/Claim/$submit``."""

    claim = _base_claim(request, PAS_CLAIM_PROFILE)
    if request.diagnoses:
        claim["diagnosis"] = [
            {
                "sequence": diagnosis.sequence,
                "diagnosisCodeableConcept": diagnosis.diagnosis.to_fhir_dict(),
            }
            for diagnosis in request.diagnoses
        ]
    if request.supporting_info:
        claim["supportingInfo"] = [item.to_fhir_dict() for item in request.supporting_info]

    return _build_bundle(request, claim, PAS_REQUEST_BUNDLE_PROFILE)


def build_prior_auth_inquiry_bundle(request: PriorAuthInquiryRequest) -> FHIRBundle:
    """Build a query-by-example Bundle for ``POST [base]/Claim/$inquire``."""

    claim = _base_claim(request, PAS_CLAIM_INQUIRY_PROFILE)
    return _build_bundle(request, claim, PAS_INQUIRY_REQUEST_BUNDLE_PROFILE)

