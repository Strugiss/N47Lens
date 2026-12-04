# Contributing

Thanks for considering a contribution to N47Lens.

## Setup

```bash
git clone https://github.com/Strugiss/N47Lens.git
cd N47Lens
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -e ".[dev,docs]"
```

## Before opening a pull request

```bash
pytest
ruff check Script/n47lens Test
mypy Script/n47lens
mkdocs build --strict
```

All four must pass. The test suite uses fake clients and must not require
network access or real tokens.

## Rules

- One change, one test. If a function has no test, it is not ready.
- Never commit tokens, `.env` files, generated reports or local backups.
- Keep the report read-only: no writes to GitHub, Zenodo, PyPI or OpenAlex.
- Document user-facing changes in `CHANGELOG.md`.

## Reporting bugs

Open an issue with the version (`n47lens --version`), the command, the
configuration section involved (redact tokens) and the expected/actual output.
