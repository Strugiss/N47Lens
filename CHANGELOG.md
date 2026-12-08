# Changelog

All notable changes to N47Lens are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [0.2.0] - 2026-12-08

### Added

- Local web GUI (`n47lens gui`): token wizard, TOML editor, run progress,
  report preview and download. Listens on `127.0.0.1` only; the token is
  never returned to the browser.
- Multi-owner GitHub configuration (`[[github.owners]]`) and multi-package
  PyPI configuration (`packages`), both backward compatible with 0.1.0.
- English report (default) and Italian (`language = "it"`), for text and HTML.
- Offline i18n catalogs (`n47lens/i18n/`) for text and HTML strings.
- Shared `runner.esegui` used by CLI and GUI; the GUI never writes report files.
- 439 offline tests (was 310).

### Changed

- The default report language is now English; Italian remains selectable.
- The HTML report no longer loads Google Fonts: system fonts and zero external
  requests.
- Section A and F counts are dynamic ("N projects", "N repos"); the Zenodo
  total now reports 8 records.
- `sys.stdout` reconfiguration moved from import time to `cli.main`.

### Fixed

- The "Report copy saved to" line is empty in the shared runner; the text path
  is now passed explicitly.
- Configuration validation rejects string/list mismatches, duplicate owners or
  packages, non-numeric Zenodo ids and credentials in TOML.

### Known limitations

- Multi-package HTML report shows one card per package only in the text
  renderer; the HTML card expansion is planned for a follow-up.
- The GUI runs one collection at a time and has no cooperative cancel.
- Multi-owner Hacker News repo-link search uses the first owner.
- GitHub Device Flow OAuth is planned for 0.3.0.

## [0.1.0] - 2026-12-04

### Added

- Installable `n47lens` package and console command.
- TOML configuration (`n47lens.example.toml`) with validation.
- Read-only collectors for GitHub, Zenodo, PyPI, OpenAlex, Hacker News,
  Ecosyste.ms and Internet Archive.
- Text report and self-contained HTML report.
- 310 offline tests; CI on Python 3.11–3.14.
- Zenodo archive: [10.5281/zenodo.24845728](https://doi.org/10.5281/zenodo.24845728)
  (concept DOI [10.5281/zenodo.24845727](https://doi.org/10.5281/zenodo.24845727)).
- Software Heritage: `swh:1:snp:88494981f12250ce51b6e3b0293d626dd279c888`.

### Changed

- Package, command, report brand and User-Agent renamed from PublishMonitor
  to N47Lens.
- Credentials read from environment variables or a local `.env`; absolute
  user paths removed from the code.

### Known limitations

- The report is in Italian; English output is planned for 0.2.0.
- No GUI yet; the local web GUI is planned for 0.2.0.
- One GitHub owner and one PyPI package per run.
