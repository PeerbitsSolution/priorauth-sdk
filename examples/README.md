# Beginner Examples

These examples demonstrate the SDK without contacting a payer or using real healthcare data.

## Setup

```bash
git clone https://github.com/PeerbitsSolution/priorauth-sdk.git
cd priorauth-sdk
python -m pip install .
```

## 1. Build a submit Bundle

```bash
python examples/build_submit_bundle.py
```

The script creates a typed `PriorAuthRequest`, passes it to
`build_prior_auth_submit_bundle`, and prints the FHIR JSON that an application could send to
`POST [base]/Claim/$submit`.

Start with this example when learning how Python input becomes a PAS Bundle. The shared
synthetic Patient, payer, provider, Coverage, and service are defined in
[`_sample_data.py`](_sample_data.py).

## 2. Build an inquiry Bundle

```bash
python examples/build_inquiry_bundle.py
```

The script builds the query-by-example Bundle used with `POST [base]/Claim/$inquire`.
An inquiry needs patient, payer, requesting provider, coverage, and service information; a
Claim identifier alone is not enough.

## 3. Parse a payer response

```bash
python examples/parse_response.py
```

The script reads a synthetic denied ClaimResponse and prints a simpler result containing
`status = "denied"`, per-item adjudication, and the coded denial reason.

## 4. Validate a Claim

```bash
python examples/validate_claim.py
```

The script checks an intentionally invalid Claim and reports `missing_priority` at the
`priority` path. Structural validation helps catch common mistakes before transmission, but
it is not complete PAS conformance certification.

## Next steps

- Read the main [Quick Start](../README.md#4-quick-start).
- Review the synthetic [fixtures](../fixtures/).
- Read the [operations reference](../docs/OPERATIONS_REFERENCE.md).
- Connect the generated dictionary to your own authenticated FHIR HTTP client.
