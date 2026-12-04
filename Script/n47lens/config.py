# -*- coding: utf-8 -*-
"""N47Lens configuration: public defaults and optional TOML overrides.

The module keeps the historical N47Lab defaults so the existing test suite and
the legacy invocation keep working. A user can supply a TOML file with
``--config``; :func:`load_config` reads it and :func:`apply_config` updates the
globals used by the collectors. No credentials live here.
"""

import os
import tomllib

GITHUB_API = "https://api.github.com"
OWNER = "Strugiss"
REPOS = [
    "TriviumCAD",
    "TRILogos",
    "N47Lab-QuantumResearch",
    "pasm-experiments",
    "research-timeline",
    "N47Lab",
]
ZENODO_API = "https://zenodo.org/api/records"
PYPI_API = "https://pypi.org/pypi"
PYPISTATS_API = "https://pypistats.org/api/packages"
OPENALEX_API = "https://api.openalex.org"

# Credentials: environment first, then a local .env. No absolute user paths.
ENV_PATH = os.path.join(os.getcwd(), ".env")
ENV_PATHS = [
    ENV_PATH,
    os.path.join(os.path.expanduser("~"), ".config", "n47lens", ".env"),
]

REPORT_PATH = os.path.join(os.getcwd(), "n47lens-report.txt")
REPORT_TITLE = "N47Lens"
REPORT_LANGUAGE = "it"

SLEEP = 1.4
MAX_LOG = 8
TIMEOUT_SEC = 20
BACKOFF_SEC = 3.0
RETRY_PYPI_SEC = 10
MAX_ISSUE_CAMPIONE = 10

ZENODO_RECORDS = [
    ("23247547", "research-timeline v0.3.0"),
    ("21938548", "PRL preprint"),
    ("21893791", "dossier pi-echo"),
    ("21893741", "duplicato timeline v0.2.0"),
    ("21862618", "research-timeline v0.2.3"),
    ("21856082", "N47Lab-QuantumResearch v1.0.5"),
    ("21830154", "N47Lab v1.0.1"),
    ("21830151", "pasm-experiments v1.0.1"),
]
PYPI_PACKAGE = "research-timeline"
OPENALEX_MAILTO = "2injob.at2@gmail.com"
ORCID = "0009-0008-9201-6080"
CASI_SOTTOMISSIONE = [
    ("JOSS", "openjournals", "joss-reviews", 11102, "2026-08-07"),
    ("pyOpenSci", "pyOpenSci", "software-submission", 338, "2026-08-11"),
]
TERMINI_MENZIONI = [
    "Strugiss",
    "N47Lab",
    "TriviumCAD",
    "TRILogos",
    "research-timeline",
    "pasm-experiments",
    "N47Lab-QuantumResearch",
]

HN_API = "https://hn.algolia.com/api/v1"
HN_HITS = 20
HN_TOP = 3
ECOSYSTEMS_REPOS_API = "https://repos.ecosyste.ms/api/v1"
ECOSYSTEMS_PACKAGES_API = "https://packages.ecosyste.ms/api/v1"
ECOSYSTEMS_REGISTRY = "pypi.org"
ARCHIVE_API = "https://archive.org/advancedsearch.php"
ARCHIVE_ROWS = 20
ARCHIVE_TOP = 3
ARCHIVE_QUERIES = [
    ("DOI PRL", '"zenodo.21938548"'),
    ("Titolo PRL", '"Observation of a Classical Prethermal Discrete Time Crystal"'),
    ("research-timeline", '"research-timeline"'),
]


def repo_full(nome: str) -> str:
    """Return ``owner/name`` for a repository name."""
    return OWNER + "/" + nome


def load_config(path: str) -> dict:
    """Read a TOML configuration file.

    Raises:
        ValueError: if the file is missing, unreadable, invalid TOML, or the
            root is not a table.
    """
    try:
        with open(path, "rb") as f:
            data = tomllib.load(f)
    except OSError as exc:
        raise ValueError(f"impossibile leggere il file di configurazione {path}: {exc}") from exc
    except tomllib.TOMLDecodeError as exc:
        raise ValueError(f"TOML non valido in {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError(f"la radice della configurazione deve essere una tabella: {path}")
    return data


def apply_config(data: dict) -> None:
    """Apply a parsed TOML configuration to the module globals.

    Unknown keys are ignored; malformed values raise ``ValueError`` with a
    message that names the offending section.
    """
    global OWNER, REPOS, ZENODO_RECORDS, PYPI_PACKAGE, OPENALEX_MAILTO, ORCID
    global CASI_SOTTOMISSIONE, TERMINI_MENZIONI, ARCHIVE_QUERIES
    global REPORT_TITLE, REPORT_LANGUAGE

    github = data.get("github", {})
    if github:
        if "owner" in github:
            OWNER = str(github["owner"]).strip()
        if "repos" in github:
            REPOS = [str(x).strip() for x in github["repos"] if str(x).strip()]

    zenodo = data.get("zenodo", {})
    if zenodo and "records" in zenodo:
        ZENODO_RECORDS = [
            (str(item["id"]), str(item.get("label", "")))
            for item in zenodo["records"]
        ]

    pypi = data.get("pypi", {})
    if pypi and "package" in pypi:
        PYPI_PACKAGE = str(pypi["package"]).strip()

    openalex = data.get("openalex", {})
    if openalex:
        if "mailto" in openalex:
            OPENALEX_MAILTO = str(openalex["mailto"]).strip()
        if "orcid" in openalex:
            ORCID = str(openalex["orcid"]).strip()

    submissions = data.get("submissions", {})
    if submissions and "cases" in submissions:
        CASI_SOTTOMISSIONE = [
            (
                str(item["name"]),
                str(item["org"]),
                str(item["repo"]),
                int(item["number"]),
                str(item["since"]),
            )
            for item in submissions["cases"]
        ]

    mentions = data.get("mentions", {})
    if mentions and "terms" in mentions:
        TERMINI_MENZIONI = [str(x) for x in mentions["terms"]]

    archive = data.get("archive", {})
    if archive and "queries" in archive:
        ARCHIVE_QUERIES = [
            (str(item["label"]), str(item["query"]))
            for item in archive["queries"]
        ]

    report = data.get("report", {})
    if report:
        if "title" in report:
            REPORT_TITLE = str(report["title"]).strip()
        if "language" in report:
            language = str(report["language"]).lower()
            if language not in ("en", "it"):
                raise ValueError("report.language deve essere 'en' oppure 'it'")
            REPORT_LANGUAGE = language
