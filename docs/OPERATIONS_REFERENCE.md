# PAS Operations Reference

This page describes the focused operation boundary implemented by `priorauth-sdk`. It targets HL7 Da Vinci PAS 2.2.1 on FHIR R4. Always consult the published Implementation Guide for normative requirements.

## `$submit`

**Endpoint:** `POST [base]/Claim/$submit`

The operation input is one PAS Request Bundle supplied through the operation's `resource` parameter. On the wire, implementations post the JSON Bundle itself. The Bundle:

- uses `type = "collection"`;
- declares the PAS request Bundle profile;
- places exactly one PAS Claim or PAS Claim Update first;
- includes the Patient, Coverage, payer, provider, and other resources referenced by the Claim; and
- assigns a `fullUrl` to each entry.

The operation returns a PAS Response Bundle containing a ClaimResponse, or an OperationOutcome when processing fails. `build_prior_auth_submit_bundle` creates initial request Bundles. `parse_claim_response` accepts either a direct ClaimResponse or a response Bundle.

## `$inquire`

**Endpoint:** `POST [base]/Claim/$inquire`

This is query-by-example, not a lookup using only a Claim id. Its input is a PAS Inquiry Request Bundle containing a PAS Claim Inquiry and all referenced resources. The query must identify the patient, payer, and requesting provider. A service item is also needed; use the IG's documented not-applicable coding when the inquiry is not restricted to a particular service.

The operation returns a Parameters resource with zero or more `responseBundle` parameters. Each resource value is a PAS Inquiry Response Bundle containing a ClaimResponse. `build_prior_auth_inquiry_bundle` creates the request, and `parse_claim_response` can traverse the Parameters wrapper.

## Updates and cancellations

PAS 2.2.1 does not define separate `$update` or `$cancel` endpoints. Both behaviors use a PAS Claim Update submitted through `$submit`:

- an update relates the new Claim to the previous request and marks changed content according to the PAS profile;
- a full cancellation uses the cancellation certification semantics defined by the profile; and
- individual items may be cancelled within an update.

This release documents those behaviors but does not provide update or cancellation builders.

## Transport boundary

This package creates and parses FHIR data only. Endpoint discovery, HTTP, SMART/UDAP authentication, retries, subscriptions, logging, consent, and audit policy belong to the consuming application.

## References

- [PAS 2.2.1 home](https://hl7.org/fhir/us/davinci-pas/)
- [`Claim/$submit` OperationDefinition](https://hl7.org/fhir/us/davinci-pas/2.2.1/en/OperationDefinition-Claim-submit.html)
- [`Claim/$inquire` OperationDefinition](https://hl7.org/fhir/us/davinci-pas/2.2.1/en/OperationDefinition-Claim-inquiry.html)
- [CMS-0057-F fact sheet](https://www.cms.gov/newsroom/fact-sheets/cms-interoperability-prior-authorization-final-rule-cms-0057-f)

