# N47Lens

[![CI](https://github.com/Strugiss/N47Lens/actions/workflows/ci.yml/badge.svg)](https://github.com/Strugiss/N47Lens/actions/workflows/ci.yml)
[![Docs](https://github.com/Strugiss/N47Lens/actions/workflows/docs.yml/badge.svg)](https://strugiss.github.io/N47Lens/)
[![PyPI](https://img.shields.io/pypi/v/n47lens)](https://pypi.org/project/n47lens/)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24845728.svg)](https://doi.org/10.5281/zenodo.24845728)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/)

N47Lens monitors the **online presence of research outputs** across GitHub, Zenodo, PyPI and OpenAlex, and produces a read-only report in text and HTML. It never modifies remote resources and never prints tokens.

## What it reads

- **GitHub API** — repositories, releases and downloads, issues/PRs, CI/actions, traffic, notifications.
- **Zenodo** — public records (views and downloads).
- **PyPI** — package version and downloads (via pypistats).
- **OpenAlex** — author by ORCID and citations of Zenodo DOIs.
- **Hacker News, Ecosyste.ms, Internet Archive** — optional mentions and archive hits.

## Requirements

- Python >= 3.11
- A GitHub token with read-only access (required for the GitHub section)
- Optional `GH_NOTIF_TOKEN` for notifications

## Install

```bash
pip install n47lens
# or from source
git clone https://github.com/Strugiss/N47Lens.git
cd N47Lens
pip install -e ".[dev]"
```

## Quick start

```bash
cp n47lens.example.toml n47lens.toml
# edit n47lens.toml with your owner, repos, Zenodo records and package
export GITHUB_TOKEN=...
n47lens --config n47lens.toml --output report.txt
```

The HTML report is written next to the text report (`report.html`), unless you pass `--no-html`.

## Configuration

The TOML file has these sections:

| Section | Keys |
|---|---|
| `[report]` | `title`, `language` (`en`/`it`), `output` |
| `[github]` | `owner`, `repos` |
| `[zenodo]` | `records` (`id`, `label`) |
| `[pypi]` | `package` |
| `[openalex]` | `mailto`, `orcid` |
| `[submissions]` | `cases` (`name`, `org`, `repo`, `number`, `since`) |
| `[mentions]` | `terms` |
| `[archive]` | `queries` (`label`, `query`) |

See [`n47lens.example.toml`](n47lens.example.toml) for a complete example.

## CLI

| Option | Description |
|---|---|
| `--config PATH` | TOML configuration file |
| `--output`, `-o` | Text report path |
| `--html PATH` | HTML report path |
| `--no-html` | Do not write the HTML report |
| `--version` | Show the version |
| `--help` | Show the help |

The report is in **English by default**; set `[report] language = "it"` for Italian.

## Local GUI

```bash
n47lens gui --config n47lens.toml
```

Opens `http://127.0.0.1:8765/` (loopback only): token wizard, TOML editor,
run progress, report preview and download. The token stays in the process or
in `~/.config/n47lens/.env`; it is never returned to the browser.

## Output

The text report contains the GitHub, Zenodo, PyPI, OpenAlex and mention sections, plus a "RICHIEDE AZIONE?" summary. The HTML report is a self-contained page with inline CSS and no external requests.

## Privacy

- Tokens are read from environment variables or a local `.env`; they are never printed.
- The report contains public data, but review it before sharing: it may include repository names and submission links.
- N47Lens is read-only on every remote service.

## Development

```bash
pip install -e ".[dev]"
pytest
ruff check Script/n47lens Test
mypy Script/n47lens
```

The test suite uses fake clients and zero network access.

## License

MIT — see [LICENSE](LICENSE).

## Citation

If you use N47Lens in your research, cite the Zenodo archive:

- Version DOI: [10.5281/zenodo.24845728](https://doi.org/10.5281/zenodo.24845728)
- Concept DOI (all versions): [10.5281/zenodo.24845727](https://doi.org/10.5281/zenodo.24845727)

A machine-readable citation is provided in [CITATION.cff](CITATION.cff).

## Archive

- Software Heritage: `swh:1:snp:88494981f12250ce51b6e3b0293d626dd279c888`
