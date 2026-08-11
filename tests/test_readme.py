from __future__ import annotations

from pathlib import Path
from typing import Any


def test_readme_quick_start_executes() -> None:
    readme = Path(__file__).parents[1].joinpath("README.md").read_text(encoding="utf-8")
    quick_start = readme.split("## 4. Quick Start", maxsplit=1)[1]
    code = quick_start.split("```python", maxsplit=1)[1].split("```", maxsplit=1)[0]
    namespace: dict[str, Any] = {}

    exec(compile(code, "README.md", "exec"), namespace)

    payload = namespace["payload"]
    assert payload["resourceType"] == "Bundle"
    assert payload["entry"][0]["resource"]["use"] == "preauthorization"
