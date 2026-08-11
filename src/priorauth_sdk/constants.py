"""FHIR and PAS identifiers supported by this release."""

FHIR_VERSION = "4.0.1"
PAS_IG_VERSION = "2.2.1"

PAS_BASE = "http://hl7.org/fhir/us/davinci-pas/StructureDefinition"
PAS_CLAIM_PROFILE = f"{PAS_BASE}/profile-claim"
PAS_CLAIM_INQUIRY_PROFILE = f"{PAS_BASE}/profile-claim-inquiry"
PAS_CLAIM_RESPONSE_PROFILE = f"{PAS_BASE}/profile-claimresponse"
PAS_REQUEST_BUNDLE_PROFILE = f"{PAS_BASE}/profile-pas-request-bundle"
PAS_INQUIRY_REQUEST_BUNDLE_PROFILE = f"{PAS_BASE}/profile-pas-inquiry-request-bundle"
PAS_RESPONSE_BUNDLE_PROFILE = f"{PAS_BASE}/profile-pas-response-bundle"

REVIEW_ACTION_URL = f"{PAS_BASE}/extension-reviewAction"
REVIEW_ACTION_CODE_URL = f"{PAS_BASE}/extension-reviewActionCode"
X12_REVIEW_ACTION_SYSTEM = "https://codesystem.x12.org/005010/306"
PROCESS_PRIORITY_SYSTEM = "http://terminology.hl7.org/CodeSystem/processpriority"
CLAIM_TYPE_SYSTEM = "http://terminology.hl7.org/CodeSystem/claim-type"

SUPPORTED_REVIEW_ACTIONS = {
    "A1": "approved",
    "A2": "partial",
    "A3": "denied",
    "A4": "pended",
}

