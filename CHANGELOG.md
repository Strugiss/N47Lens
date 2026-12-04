# Changelog

All notable changes to N47Lens are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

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
