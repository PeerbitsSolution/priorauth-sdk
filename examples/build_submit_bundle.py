"""Build and print a synthetic PAS submit Bundle."""

from __future__ import annotations

import json

from _sample_data import sample_submit_request

from priorauth_sdk import build_prior_auth_submit_bundle


def main() -> None:
    request = sample_submit_request()
    bundle = build_prior_auth_submit_bundle(request)
    print(json.dumps(bundle.to_fhir_dict(), indent=2))


if __name__ == "__main__":
    main()
