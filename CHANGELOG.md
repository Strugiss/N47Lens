# Changelog

All notable changes to N47Lens are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [0.3.0] - 2026-12-20

### Added

- **Desktop GUI** (`n47lens desktop`, console script `n47lens-desktop`): one
  tkinter/ttk window in Italian for non-technical users. Guided configuration
  (GitHub owner and repos, optional Zenodo records and PyPI package, masked
  GitHub token with the "Come creare il token?" link, report language
  preselecting Italiano / English), **Analizza** button, 11-phase progress
  bar with timer, read-only text report, Save report (`.txt` + `.html`),
  Open HTML report, Open/Save configuration (conservative TOML round-trip).
- **Portable builds without Python**: PyInstaller onedir Windows zip
  (`N47Lens-0.3.0-Windows-x86_64.zip`, double-click `N47Lens.exe`) and Linux
  tar.gz (`N47Lens-0.3.0-Linux-x86_64.tar.gz`, `./n47lens.sh`), with
  `LEGGIMI.txt`, `LICENSE`, `n47lens.example.toml`. Build sources in
  `Packaging/` (spec, entry point, `build_windows.ps1`, `build_linux.sh`);
  artifacts and `.sha256` in `Release/`.
- `n47lens.gui_desktop` package in three layers: `modello` (form <-> TOML
  dict, zero Tk), `motore` (worker thread + event queue, one run at a time),
  `finestra` (Tk/ttk window). Reuses `runner.esegui`.
- `n47lens.credenziali`: shared `.env` path and token helpers for the web
  and desktop GUIs (`~/.config/n47lens/.env`, atomic write, `0600` on POSIX,
  environment before file, in-memory token wins).
- `n47lens.toml_out`: minimal stdlib TOML serializer (round-trip verified
  with `tomllib`; dates emitted as ISO strings; unsupported types rejected).
- Desktop configuration is saved to `~/.config/n47lens/n47lens.toml` (no
  token) and loaded at startup; `--config PATH` forces a file.
- **Optional sources**: `[pypi] packages = []` is valid and disables PyPI;
  an empty `openalex.orcid` skips the author profile; an empty package skips
  the Ecosyste.ms package card. Report sections H and K say "not configured"
  instead of showing false errors.
- New tests: TOML serializer, credentials, desktop model, engine and Tk
  window (real window in-process, skipped without display), optional sources
  extensions, and the GUI acceptance harness (`Test/collaudi/`); 518 tests.

### Changed

- The web GUI reads credentials through `n47lens.credenziali` (same `.env`;
  process environment variables now apply there too).
- `pyproject.toml`: version `0.3.0`, `n47lens-desktop` script, `build` extra
  (`pyinstaller>=6.19`), pytest runs with `--capture=sys` (on Windows the fd
  capture intermittently broke Tcl/Tk startup in the desktop GUI tests).

### Known limitations

- No GitHub Device Flow OAuth in 0.3.0 (deferred to 0.4.0): the desktop GUI
  uses a read-only token field with a link to the GitHub token page.
- The desktop form cannot represent multi-owner (`[[github.owners]]`) or
  multi-package configurations: opening them is refused with a message; use
  the CLI or the web GUI.
- One run at a time, no cooperative cancel (long runs may take minutes).
- "Ricorda sul computer" writes the token in clear text to
  `~/.config/n47lens/.env` (the masked entry protects only the view).
- Portable builds are not code-signed (possible antivirus heuristics) and the
  Linux build is tied to the glibc of the build machine.
- The desktop window needs a graphical session; without display `n47lens
  desktop` exits with code 2 and a clear message.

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
