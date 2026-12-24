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
| `[github]` | `owner`, `repos` (or `[[github.owners]]`) |
| `[zenodo]` | `records` (`id`, `label`); `[]` = none |
| `[pypi]` | `package` or `packages`; `packages = []` = no PyPI |
| `[openalex]` | `mailto`, `orcid`; empty `orcid` skips the author |
| `[submissions]` | `cases` (`name`, `org`, `repo`, `number`, `since`) |
| `[mentions]` | `terms` |
| `[archive]` | `queries` (`label`, `query`) |

All the optional sections can be empty: a minimal configuration with only
GitHub (`owner`, `repos`, `[pypi] packages = []`, empty records/terms/queries)
is valid.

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

## Desktop GUI and portable builds (0.3.0)

```bash
n47lens desktop          # or, after pip install: n47lens-desktop
```

Opens a single **tkinter/ttk** window in Italian for non-technical users:

- guided configuration: GitHub owner and repositories, optional Zenodo
  records (`id | label` per line) and PyPI package, masked GitHub token with
  the link "Come creare il token?", report language preselecting **Italiano**
  (`English` selectable; the global default stays `en` for CLI and web GUI);
- **Analizza** button: progress bar with the 11 phases, timer and read-only
  text report; **Salva report…** writes `.txt` and `.html`; **Apri report
  HTML** opens the saved HTML or a temporary copy in the system browser;
- **Apri/Salva configurazione…**: conservative TOML round-trip (advanced
  sections are preserved; multi-owner/multi-package files are refused with a
  message — use the CLI or the web GUI for those).

The configuration is saved to `~/.config/n47lens/n47lens.toml` (never the
token) and loaded at startup; `--config PATH` forces a file. The token is
kept in memory unless "Ricorda sul computer" is checked: then it is written
in clear text to `~/.config/n47lens/.env` (0600 on POSIX). No GitHub Device
Flow OAuth in 0.3.0 (planned for 0.4.0).

The desktop window uses Python's stdlib tkinter (on Linux install
`python3-tk` if missing). **Portable builds without Python**: extract
`N47Lens-0.3.0-Windows-x86_64.zip` and double-click `N47Lens.exe`, or extract
`N47Lens-0.3.0-Linux-x86_64.tar.gz` and run `./n47lens.sh`. Build sources
(spec PyInstaller onedir, entry point, scripts, `LEGGIMI.txt`) live in
`Packaging/`; artifacts and `.sha256` in `Release/`.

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
