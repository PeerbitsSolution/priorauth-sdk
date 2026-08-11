"""Obvious synthetic data shared by the runnable builder examples."""

from __future__ import annotations

from datetime import datetime, timezone

from priorauth_sdk import (
    CodeableConcept,
    Coding,
    FHIRReference,
    Identifier,
    PriorAuthInquiryRequest,
    PriorAuthItem,
    PriorAuthRequest,
    Quantity,
    ReferencedResource,
)


def sample_resources() -> tuple[ReferencedResource, ...]:
    """Return the minimum referenced resources used by both builders."""

    return (
        ReferencedResource(
            fullUrl="urn:uuid:synthetic-patient",
            resource={"resourceType": "Patient", "id": "synthetic-patient"},
        ),
        ReferencedResource(
            fullUrl="urn:uuid:synthetic-payer",
            resource={"resourceType": "Organization", "id": "synthetic-payer"},
        ),
        ReferencedResource(
            fullUrl="urn:uuid:synthetic-provider",
            resource={"resourceType": "Organization", "id": "synthetic-provider"},
        ),
        ReferencedResource(
            fullUrl="urn:uuid:synthetic-coverage",
            resource={"resourceType": "Coverage", "id": "synthetic-coverage"},
        ),
    )


def sample_item() -> PriorAuthItem:
    """Return one invented requested service."""

    return PriorAuthItem(
        sequence=1,
        product_or_service=CodeableConcept(
            coding=(
                Coding(
                    system="http://example.org/synthetic/services",
                    code="SYNTHETIC-SERVICE",
                    display="Synthetic service",
                ),
            )
        ),
        quantity=Quantity(value=1),
    )


def sample_submit_request() -> PriorAuthRequest:
    """Return a complete minimal request for the submit builder."""

    return PriorAuthRequest(
        bundle_identifier=Identifier(
            system="urn:example:transactions", value="synthetic-submit-001"
        ),
        claim_identifier=Identifier(system="urn:example:claims", value="synthetic-claim-001"),
        claim_full_url="urn:uuid:synthetic-claim",
        created=datetime(2026, 8, 10, tzinfo=timezone.utc),
        patient_ref=FHIRReference(reference="urn:uuid:synthetic-patient"),
        insurer_ref=FHIRReference(reference="urn:uuid:synthetic-payer"),
        provider_ref=FHIRReference(reference="urn:uuid:synthetic-provider"),
        coverage_ref=FHIRReference(reference="urn:uuid:synthetic-coverage"),
        priority="normal",
        items=(sample_item(),),
        resources=sample_resources(),
    )


def sample_inquiry_request() -> PriorAuthInquiryRequest:
    """Return a complete query-by-example request for the inquiry builder."""

    return PriorAuthInquiryRequest(
        bundle_identifier=Identifier(
            system="urn:example:transactions", value="synthetic-inquiry-001"
        ),
        claim_identifier=Identifier(system="urn:example:claims", value="synthetic-claim-001"),
        claim_full_url="urn:uuid:synthetic-inquiry",
        created=datetime(2026, 8, 10, tzinfo=timezone.utc),
        patient_ref=FHIRReference(reference="urn:uuid:synthetic-patient"),
        insurer_ref=FHIRReference(reference="urn:uuid:synthetic-payer"),
        provider_ref=FHIRReference(reference="urn:uuid:synthetic-provider"),
        coverage_ref=FHIRReference(reference="urn:uuid:synthetic-coverage"),
        priority="normal",
        items=(sample_item(),),
        resources=sample_resources(),
    )
