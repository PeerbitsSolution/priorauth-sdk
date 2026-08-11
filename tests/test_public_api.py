from __future__ import annotations

import priorauth_sdk


def test_version_and_ig_are_public() -> None:
    assert priorauth_sdk.__version__ == "0.1.0"
    assert priorauth_sdk.FHIR_VERSION == "4.0.1"
    assert priorauth_sdk.PAS_IG_VERSION == "2.2.1"


def test_all_public_exports_exist() -> None:
    assert all(hasattr(priorauth_sdk, name) for name in priorauth_sdk.__all__)

