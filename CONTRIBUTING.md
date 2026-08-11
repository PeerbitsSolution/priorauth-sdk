# Contributing to priorauth-sdk

Thank you for contributing to this focused, specification-grounded SDK.

## Development setup

```bash
git clone https://github.com/PeerbitsSolution/priorauth-sdk.git
cd priorauth-sdk
python -m venv .venv
. .venv/bin/activate
python -m pip install -e ".[dev]"
```

This installs the checked-out GitHub source in editable mode. GitHub is the project distribution channel.

Run all local checks before opening a pull request:

```bash
ruff check .
mypy src
pytest
python -m build
```

## Change requirements

- Ground PAS behavior in the pinned published Implementation Guide, not its continuous build.
- Update code, synthetic fixtures, tests, documentation, and the changelog together.
- Preserve the focused boundary: no HTTP client, payer decision logic, CRD/DTR implementation, or X12 translation.
- Do not claim full PAS conformance based on the package's structural checks.
- Do not add complete third-party terminology lists without verified redistribution rights.

## Prohibited data

Never commit real or realistic patient, member, provider, payer, coverage, claim, authorization, credential, client, or production data. Examples must use obvious synthetic identifiers and `example.org` code systems where a normative code is unnecessary.

