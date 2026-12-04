# Installation

## Requirements

- Python >= 3.11
- A GitHub token with read-only access to the repositories you monitor
- Optional `GH_NOTIF_TOKEN` for notifications

## From PyPI

```bash
pip install n47lens
```

## From source

```bash
git clone https://github.com/Strugiss/N47Lens.git
cd N47Lens
pip install -e ".[dev]"
```

## Verify

```bash
n47lens --version
n47lens --help
```

## Credentials

N47Lens reads `GITHUB_TOKEN` and `GH_NOTIF_TOKEN` from the environment first,
then from a local `.env` file. Copy `.env.example` and fill in your tokens:

```bash
cp .env.example .env
# edit .env
```

Tokens are never printed and never written into the report.
