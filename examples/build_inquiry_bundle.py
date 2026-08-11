"""Build and print a synthetic PAS inquiry Bundle."""

from __future__ import annotations

import json

from _sample_data import sample_inquiry_request

from priorauth_sdk import build_prior_auth_inquiry_bundle


def main() -> None:
    request = sample_inquiry_request()
    bundle = build_prior_auth_inquiry_bundle(request)
    print(json.dumps(bundle.to_fhir_dict(), indent=2))


if __name__ == "__main__":
    main()
