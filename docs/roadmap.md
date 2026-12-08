# Roadmap

## 0.1.0 — first public CLI release

- Installable package and `n47lens` command.
- TOML configuration and environment-based credentials.
- Text and HTML reports, read-only.
- 310 offline tests, CI on Python 3.11–3.14.
- MIT license.

## 0.2.0 — bilingual report and GUI — **released 2026-12-08**

- English output by default; Italian selectable with `language = "it"`.
- Local web GUI: token wizard, configuration, run progress, report preview and
  export.
- Multi-owner and multi-package configuration.

## 1.0.0 — stable API

- Freeze the TOML schema and the report structure.
- Documentation site published on GitHub Pages.
- PyPI, Zenodo DOI and Software Heritage archive for the release.
- External review (pyOpenSci).

## Non-goals

- N47Lens is not a database, a dashboard service, or a replacement for an
  electronic lab notebook.
- It does not write to GitHub, Zenodo, PyPI or OpenAlex.
