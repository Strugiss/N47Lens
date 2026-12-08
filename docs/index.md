# N47Lens

N47Lens monitors the **online presence of research outputs** across GitHub,
Zenodo, PyPI and OpenAlex, and produces a read-only report in text and HTML.
It never modifies remote resources and never prints tokens.

## What it reads

- **GitHub** — repositories, releases and downloads, issues/PRs, CI/actions,
  traffic and notifications.
- **Zenodo** — public records: views and downloads.
- **PyPI** — package version and downloads (via pypistats).
- **OpenAlex** — author by ORCID and citations of Zenodo DOIs.
- **Hacker News, Ecosyste.ms, Internet Archive** — optional mentions.

## Status

**0.2.0** — English report by default (Italian selectable), local web GUI,
multi-owner and multi-package configuration.
**0.1.0** — first public CLI release.

## Quick start

```bash
pip install n47lens
cp n47lens.example.toml n47lens.toml
# edit n47lens.toml
export GITHUB_TOKEN=...
n47lens --config n47lens.toml --output report.txt
```

The HTML report is written next to the text report, unless you pass
`--no-html`.

## Design

- **Read-only**: no writes to GitHub, Zenodo, PyPI or OpenAlex.
- **Local-first**: one TOML configuration, one text report, one HTML page.
- **Tested offline**: the test suite uses fake clients and zero network access.
- **MIT licensed**.
