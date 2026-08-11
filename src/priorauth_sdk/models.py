"""Public models for the focused PAS SDK surface."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, PositiveInt, field_validator, model_validator

from .constants import CLAIM_TYPE_SYSTEM


class FHIRModel(BaseModel):
    """Base model with FHIR aliases and deterministic JSON-ready output."""

    model_config = ConfigDict(populate_by_name=True, extra="forbid", frozen=True)

    def to_fhir_dict(self) -> dict[str, Any]:
        return self.model_dump(by_alias=True, exclude_none=True, mode="json")


class FHIRWireModel(FHIRModel):
    """Focused FHIR model that preserves profile fields outside this SDK's subset."""

    model_config = ConfigDict(populate_by_name=True, extra="allow", frozen=True)


class Coding(FHIRModel):
    system: str
    code: str
    display: str | None = None


class CodeableConcept(FHIRModel):
    coding: tuple[Coding, ...] = Field(min_length=1)
    text: str | None = None


class Identifier(FHIRModel):
    system: str
    value: str


class FHIRReference(FHIRModel):
    reference: str


class Quantity(FHIRModel):
    value: float = Field(gt=0)
    unit: str | None = None
    system: str | None = None
    code: str | None = None


class ReferencedResource(FHIRModel):
    full_url: str = Field(alias="fullUrl")
    resource: dict[str, Any]

    @field_validator("resource")
    @classmethod
    def require_resource_type(cls, value: dict[str, Any]) -> dict[str, Any]:
        resource_type = value.get("resourceType")
        if not isinstance(resource_type, str) or not resource_type:
            raise ValueError("resource must contain a non-empty resourceType")
        return value


class PriorAuthItem(FHIRModel):
    sequence: PositiveInt
    product_or_service: CodeableConcept = Field(alias="productOrService")
    quantity: Quantity
    supporting_info_sequence: tuple[PositiveInt, ...] = Field(
        default=(), alias="supportingInfoSequence"
    )


class PriorAuthDiagnosis(FHIRModel):
    sequence: PositiveInt
    diagnosis: CodeableConcept


class PriorAuthSupportingInfo(FHIRModel):
    sequence: PositiveInt
    category: CodeableConcept
    value_reference: FHIRReference = Field(alias="valueReference")


def _default_claim_type() -> CodeableConcept:
    return CodeableConcept(coding=(Coding(system=CLAIM_TYPE_SYSTEM, code="professional"),))


_RESERVED_CLAIM_FIELDS = {
    "resourceType",
    "meta",
    "identifier",
    "status",
    "type",
    "use",
    "patient",
    "created",
    "insurer",
    "provider",
    "priority",
    "insurance",
    "item",
    "diagnosis",
    "supportingInfo",
}


class PriorAuthRequest(FHIRModel):
    bundle_identifier: Identifier
    claim_identifier: Identifier
    claim_full_url: str
    created: datetime
    patient_ref: FHIRReference
    insurer_ref: FHIRReference
    provider_ref: FHIRReference
    coverage_ref: FHIRReference
    priority: Literal["stat", "normal"]
    items: tuple[PriorAuthItem, ...] = Field(min_length=1)
    resources: tuple[ReferencedResource, ...] = Field(min_length=4)
    claim_type: CodeableConcept = Field(default_factory=_default_claim_type)
    diagnoses: tuple[PriorAuthDiagnosis, ...] = ()
    supporting_info: tuple[PriorAuthSupportingInfo, ...] = ()
    additional_claim_fields: dict[str, Any] = Field(default_factory=dict)

    @field_validator("additional_claim_fields")
    @classmethod
    def protect_managed_fields(cls, value: dict[str, Any]) -> dict[str, Any]:
        collisions = sorted(_RESERVED_CLAIM_FIELDS.intersection(value))
        if collisions:
            raise ValueError(f"additional_claim_fields cannot override: {', '.join(collisions)}")
        return value


class PriorAuthInquiryRequest(FHIRModel):
    bundle_identifier: Identifier
    claim_identifier: Identifier
    claim_full_url: str
    created: datetime
    patient_ref: FHIRReference
    insurer_ref: FHIRReference
    provider_ref: FHIRReference
    coverage_ref: FHIRReference
    priority: Literal["stat", "normal"] = "normal"
    items: tuple[PriorAuthItem, ...] = Field(min_length=1)
    resources: tuple[ReferencedResource, ...] = Field(min_length=4)
    claim_type: CodeableConcept = Field(default_factory=_default_claim_type)
    additional_claim_fields: dict[str, Any] = Field(default_factory=dict)

    @field_validator("additional_claim_fields")
    @classmethod
    def protect_managed_fields(cls, value: dict[str, Any]) -> dict[str, Any]:
        return PriorAuthRequest.protect_managed_fields(value)


class BundleEntry(FHIRModel):
    full_url: str = Field(alias="fullUrl")
    resource: dict[str, Any]


class FHIRBundle(FHIRModel):
    resource_type: Literal["Bundle"] = Field(default="Bundle", alias="resourceType")
    meta: dict[str, Any]
    identifier: Identifier
    type: Literal["collection"] = "collection"
    timestamp: datetime
    entry: tuple[BundleEntry, ...] = Field(min_length=1)

    @model_validator(mode="after")
    def unique_full_urls(self) -> FHIRBundle:
        full_urls = [entry.full_url for entry in self.entry]
        if len(full_urls) != len(set(full_urls)):
            raise ValueError("Bundle entry fullUrl values must be unique")
        return self


class PASClaim(FHIRWireModel):
    resource_type: Literal["Claim"] = Field(default="Claim", alias="resourceType")
    identifier: tuple[Identifier, ...] = Field(min_length=1)
    status: Literal["active"] = "active"
    type: CodeableConcept
    use: Literal["preauthorization"] = "preauthorization"
    patient: FHIRReference
    created: datetime
    insurer: FHIRReference
    provider: FHIRReference
    priority: CodeableConcept
    insurance: tuple[dict[str, Any], ...] = Field(min_length=1)
    item: tuple[dict[str, Any], ...] = Field(min_length=1)
    meta: dict[str, Any] | None = None
    diagnosis: tuple[dict[str, Any], ...] = ()
    supporting_info: tuple[dict[str, Any], ...] = Field(default=(), alias="supportingInfo")


class PASClaimResponse(FHIRWireModel):
    resource_type: Literal["ClaimResponse"] = Field(default="ClaimResponse", alias="resourceType")
    status: str
    type: CodeableConcept
    use: Literal["preauthorization"] = "preauthorization"
    patient: FHIRReference
    created: datetime
    insurer: FHIRReference
    outcome: Literal["complete", "partial", "error"]
    item: tuple[dict[str, Any], ...] = ()
    identifier: tuple[Identifier, ...] = ()
    meta: dict[str, Any] | None = None


class AuthorizationStatus(str, Enum):
    APPROVED = "approved"
    DENIED = "denied"
    PENDED = "pended"
    PARTIAL = "partial"


class AdjudicationDetail(FHIRModel):
    item_sequence: PositiveInt
    status: AuthorizationStatus
    action: Coding
    reasons: tuple[CodeableConcept, ...] = ()
    authorization_number: str | None = None


class PriorAuthOutcome(FHIRModel):
    status: AuthorizationStatus
    items: tuple[AdjudicationDetail, ...] = Field(min_length=1)
    denial_reason: CodeableConcept | None = None


class ValidationIssue(FHIRModel):
    code: str
    path: str
    message: str


class ValidationReport(FHIRModel):
    valid: bool
    issues: tuple[ValidationIssue, ...] = ()

