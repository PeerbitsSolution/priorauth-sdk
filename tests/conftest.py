from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).parents[1]


def load_fixture(relative_path: str) -> dict[str, Any]:
    return json.loads((ROOT / "fixtures" / relative_path).read_text(encoding="utf-8"))


@pytest.fixture
def submit_request_data() -> dict[str, Any]:
    return load_fixture("valid/submit-request.json")

