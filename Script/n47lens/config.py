# -*- coding: utf-8 -*-
"""Configurazione di N47Lens: default pubblici e override TOML opzionali.

Il modulo mantiene i default storici del N47Lab, così la suite esistente e
l'invocazione 0.1.0 continuano a funzionare. Un file TOML passato con
``--config`` viene letto da :func:`load_config`, validato da :func:`valida`
(errori bloccanti e avvisi), normalizzato da :func:`normalizza` (owners e
packages sempre come liste) e applicato da :func:`apply_config` ai globali
usati dai collector. Nessuna credenziale vive qui.
"""

import datetime
import os
import re
import tomllib
from dataclasses import dataclass, field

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

# Vista multi-owner (0.2.0): un gruppo per proprietario. I collector 0.1.0
# continuano a usare OWNER/REPOS; GITHUB_GROUPS sara' consumato dalla fase F6.
GITHUB_GROUPS = [{"owner": OWNER, "repos": list(REPOS)}]
OWNERS = [OWNER]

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
# F3: default inglese; [report] language = "it" per il report italiano.
REPORT_LANGUAGE = "en"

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

# Vista multi-package (0.2.0): sempre una lista. I collector 0.1.0 continuano
# a usare PYPI_PACKAGE; PYPI_PACKAGES sara' consumato dalla fase F7.
PYPI_PACKAGES = [PYPI_PACKAGE]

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


class ConfigError(ValueError):
    """Errore bloccante di configurazione (sottoclasse di ``ValueError``)."""


@dataclass
class Diagnostica:
    """Esito della validazione: errori bloccanti e avvisi non bloccanti."""

    errori: list[str] = field(default_factory=list)
    avvisi: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        """True quando non ci sono errori bloccanti."""
        return not self.errori


@dataclass
class GruppoOwner:
    """Un proprietario GitHub con i suoi repository."""

    owner: str
    repos: list[str]


@dataclass
class ConfigNormalizzata:
    """Forma unica multi-owner/multi-package derivata da :func:`valida`."""

    owners: list[GruppoOwner]
    packages: list[str]
    origine: str

    @property
    def repos(self) -> list[str]:
        """Full name ``owner/repo`` nell'ordine della configurazione."""
        return ["%s/%s" % (gruppo.owner, repo)
                for gruppo in self.owners for repo in gruppo.repos]


_SEZIONI_NOTE = {
    "github", "zenodo", "pypi", "openalex", "submissions", "mentions",
    "archive", "report",
}
_CHIAVI_NOTE = {
    "github": {"owner", "repos", "owners"},
    "zenodo": {"records"},
    "pypi": {"package", "packages"},
    "openalex": {"mailto", "orcid"},
    "submissions": {"cases"},
    "mentions": {"terms"},
    "archive": {"queries"},
    # "output" e' documentata in n47lens.example.toml ma non applicata in 0.1.0.
    "report": {"title", "language", "output"},
}
_CHIAVI_CREDENZIALI = {
    "token", "gh_token", "github_token", "gh_notif_token", "password",
    "secret", "api_key", "apikey", "auth",
}
_DATA_ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def repo_full(nome: str) -> str:
    """Return ``owner/name`` for a repository name."""
    return OWNER + "/" + nome


def _chiave_completa(percorso: str, chiave: object) -> str:
    nome = str(chiave)
    return "%s.%s" % (percorso, nome) if percorso else nome


def _stringa_non_vuota(valore: object) -> bool:
    return isinstance(valore, str) and bool(valore.strip())


def _intero_positivo(valore: object) -> bool:
    return (isinstance(valore, int) and not isinstance(valore, bool)
            and valore > 0)


def _scansiona_credenziali(nodo: object, percorso: str,
                           diagnostica: Diagnostica) -> None:
    """Cerca chiavi di credenziale a qualsiasi profondita'; mai i valori."""
    if isinstance(nodo, dict):
        for chiave, valore in nodo.items():
            qui = _chiave_completa(percorso, chiave)
            if str(chiave).strip().lower() in _CHIAVI_CREDENZIALI:
                diagnostica.errori.append(
                    "chiave di credenziale non ammessa: %s "
                    "(nessun segreto nel file di configurazione)" % qui)
            else:
                _scansiona_credenziali(valore, qui, diagnostica)
    elif isinstance(nodo, list):
        for indice, valore in enumerate(nodo):
            _scansiona_credenziali(valore, "%s[%d]" % (percorso, indice),
                                   diagnostica)


def _avvisa_chiavi_sconosciute(tabella: dict, note: set[str], percorso: str,
                               diagnostica: Diagnostica) -> None:
    for chiave in tabella:
        nome = str(chiave)
        if nome not in note and nome.strip().lower() not in _CHIAVI_CREDENZIALI:
            diagnostica.avvisi.append(
                "chiave sconosciuta ignorata: %s" % _chiave_completa(percorso, nome))


def _valida_repos(valore: object, campo: str,
                  diagnostica: Diagnostica) -> None:
    if isinstance(valore, str):
        diagnostica.errori.append(
            "%s deve essere una lista di stringhe, non una stringa" % campo)
        return
    if not isinstance(valore, list):
        diagnostica.errori.append("%s deve essere una lista di stringhe" % campo)
        return
    visti: set[str] = set()
    for indice, repo in enumerate(valore):
        if not _stringa_non_vuota(repo):
            diagnostica.errori.append(
                "%s[%d] deve essere una stringa non vuota" % (campo, indice))
            continue
        nome = str(repo).strip()
        if nome.lower() in visti:
            diagnostica.errori.append(
                "%s contiene un duplicato (case-insensitive): %s" % (campo, nome))
        else:
            visti.add(nome.lower())


def _valida_owners(owners: object, diagnostica: Diagnostica) -> None:
    if not isinstance(owners, list):
        diagnostica.errori.append(
            "github.owners deve essere una lista di tabelle")
        return
    if not owners:
        diagnostica.errori.append("github.owners non puo' essere vuota")
        return
    visti: dict[str, int] = {}
    for indice, gruppo in enumerate(owners):
        campo = "github.owners[%d]" % indice
        if not isinstance(gruppo, dict):
            diagnostica.errori.append(
                "%s deve essere una tabella con owner e repos" % campo)
            continue
        _avvisa_chiavi_sconosciute(gruppo, {"owner", "repos"}, campo, diagnostica)
        if "owner" not in gruppo:
            diagnostica.errori.append("%s.owner mancante" % campo)
        elif not _stringa_non_vuota(gruppo["owner"]):
            diagnostica.errori.append(
                "%s.owner deve essere una stringa non vuota" % campo)
        else:
            nome = str(gruppo["owner"]).strip()
            chiave = nome.lower()
            if chiave in visti:
                diagnostica.errori.append(
                    "%s.owner duplicato (case-insensitive): gia' presente in "
                    "github.owners[%d]" % (campo, visti[chiave]))
            else:
                visti[chiave] = indice
        if "repos" not in gruppo:
            diagnostica.errori.append("%s.repos mancante" % campo)
        else:
            _valida_repos(gruppo["repos"], campo + ".repos", diagnostica)


def _valida_github(github: dict, diagnostica: Diagnostica) -> None:
    forma_singola = "owner" in github or "repos" in github
    forma_multipla = "owners" in github
    if forma_singola and forma_multipla:
        diagnostica.errori.append(
            "github.owner/github.repos e [[github.owners]] sono alternativi: "
            "usare una sola forma")
        return
    if forma_multipla:
        _valida_owners(github["owners"], diagnostica)
        return
    if forma_singola:
        if "owner" in github and not _stringa_non_vuota(github["owner"]):
            diagnostica.errori.append(
                "github.owner deve essere una stringa non vuota")
        if "repos" in github:
            _valida_repos(github["repos"], "github.repos", diagnostica)


def _valida_zenodo(zenodo: dict, diagnostica: Diagnostica) -> None:
    if "records" not in zenodo:
        return
    records = zenodo["records"]
    if not isinstance(records, list):
        diagnostica.errori.append("zenodo.records deve essere una lista di tabelle")
        return
    visti: set[int] = set()
    for indice, record in enumerate(records):
        campo = "zenodo.records[%d]" % indice
        if not isinstance(record, dict):
            diagnostica.errori.append("%s deve essere una tabella" % campo)
            continue
        _avvisa_chiavi_sconosciute(record, {"id", "label"}, campo, diagnostica)
        if "id" not in record:
            diagnostica.errori.append("%s.id mancante" % campo)
        else:
            identificativo = record["id"]
            if isinstance(identificativo, bool) or not isinstance(
                    identificativo, (int, str)):
                diagnostica.errori.append("%s.id deve essere numerico" % campo)
            else:
                testo_id = str(identificativo).strip()
                if not testo_id.isdigit():
                    diagnostica.errori.append("%s.id deve essere numerico" % campo)
                elif int(testo_id) in visti:
                    diagnostica.errori.append("%s.id duplicato" % campo)
                else:
                    visti.add(int(testo_id))
        if "label" in record and not isinstance(record["label"], str):
            diagnostica.errori.append("%s.label deve essere una stringa" % campo)


def _valida_pypi(pypi: dict, diagnostica: Diagnostica) -> None:
    if "package" in pypi and "packages" in pypi:
        diagnostica.errori.append(
            "pypi.package e pypi.packages sono alternativi: usare una sola forma")
        return
    if "package" in pypi:
        if not _stringa_non_vuota(pypi["package"]):
            diagnostica.errori.append(
                "pypi.package deve essere una stringa non vuota")
        return
    if "packages" not in pypi:
        return
    packages = pypi["packages"]
    if isinstance(packages, str):
        diagnostica.errori.append(
            "pypi.packages deve essere una lista di stringhe, non una stringa")
        return
    if not isinstance(packages, list):
        diagnostica.errori.append("pypi.packages deve essere una lista di stringhe")
        return
    if not packages:
        diagnostica.errori.append("pypi.packages non puo' essere vuota")
        return
    visti: dict[str, str] = {}
    for indice, nome in enumerate(packages):
        if not _stringa_non_vuota(nome):
            diagnostica.errori.append(
                "pypi.packages[%d] deve essere una stringa non vuota" % indice)
            continue
        pulito = str(nome).strip()
        canonico = re.sub(r"[-_.]+", "-", pulito).lower()
        if canonico in visti:
            diagnostica.errori.append(
                "pypi.packages contiene duplicati equivalenti (PEP 503): "
                "%s e %s" % (visti[canonico], pulito))
        else:
            visti[canonico] = pulito


def _valida_data_iso(valore: object, campo: str,
                     diagnostica: Diagnostica) -> None:
    if isinstance(valore, datetime.date):
        return
    if not isinstance(valore, str) or not _DATA_ISO.match(valore.strip()):
        diagnostica.errori.append(
            "%s deve essere una data ISO 'AAAA-MM-GG'" % campo)
        return
    try:
        datetime.date.fromisoformat(valore.strip())
    except ValueError:
        diagnostica.errori.append("%s non e' una data ISO valida" % campo)


def _valida_submissions(submissions: dict, diagnostica: Diagnostica) -> None:
    if "cases" not in submissions:
        return
    cases = submissions["cases"]
    if not isinstance(cases, list):
        diagnostica.errori.append(
            "submissions.cases deve essere una lista di tabelle")
        return
    for indice, caso in enumerate(cases):
        campo = "submissions.cases[%d]" % indice
        if not isinstance(caso, dict):
            diagnostica.errori.append("%s deve essere una tabella" % campo)
            continue
        _avvisa_chiavi_sconosciute(
            caso, {"name", "org", "repo", "number", "since"}, campo, diagnostica)
        for chiave in ("name", "org", "repo"):
            if chiave not in caso:
                diagnostica.errori.append("%s.%s mancante" % (campo, chiave))
            elif not isinstance(caso[chiave], str):
                diagnostica.errori.append(
                    "%s.%s deve essere una stringa" % (campo, chiave))
        if "number" not in caso:
            diagnostica.errori.append("%s.number mancante" % campo)
        elif not _intero_positivo(caso["number"]):
            diagnostica.errori.append(
                "%s.number deve essere un intero positivo" % campo)
        if "since" not in caso:
            diagnostica.errori.append("%s.since mancante" % campo)
        else:
            _valida_data_iso(caso["since"], campo + ".since", diagnostica)


def _valida_mentions(mentions: dict, diagnostica: Diagnostica) -> None:
    if "terms" not in mentions:
        return
    terms = mentions["terms"]
    if isinstance(terms, str):
        diagnostica.errori.append(
            "mentions.terms deve essere una lista di stringhe, non una stringa")
        return
    if not isinstance(terms, list):
        diagnostica.errori.append("mentions.terms deve essere una lista di stringhe")
        return
    for indice, termine in enumerate(terms):
        if not isinstance(termine, str):
            diagnostica.errori.append(
                "mentions.terms[%d] deve essere una stringa" % indice)


def _valida_archive(archive: dict, diagnostica: Diagnostica) -> None:
    if "queries" not in archive:
        return
    queries = archive["queries"]
    if not isinstance(queries, list):
        diagnostica.errori.append(
            "archive.queries deve essere una lista di tabelle")
        return
    for indice, query in enumerate(queries):
        campo = "archive.queries[%d]" % indice
        if not isinstance(query, dict):
            diagnostica.errori.append("%s deve essere una tabella" % campo)
            continue
        _avvisa_chiavi_sconosciute(query, {"label", "query"}, campo, diagnostica)
        for chiave in ("label", "query"):
            if chiave not in query:
                diagnostica.errori.append("%s.%s mancante" % (campo, chiave))
            elif not isinstance(query[chiave], str):
                diagnostica.errori.append(
                    "%s.%s deve essere una stringa" % (campo, chiave))


def _valida_openalex(openalex: dict, diagnostica: Diagnostica) -> None:
    for chiave in ("mailto", "orcid"):
        if chiave in openalex and not isinstance(openalex[chiave], str):
            diagnostica.errori.append(
                "openalex.%s deve essere una stringa" % chiave)


def _valida_report(report: dict, diagnostica: Diagnostica) -> None:
    if "title" in report and not isinstance(report["title"], str):
        diagnostica.errori.append("report.title deve essere una stringa")
    if "language" in report:
        lingua = report["language"]
        if not isinstance(lingua, str) or lingua.strip().lower() not in ("en", "it"):
            diagnostica.errori.append("report.language deve essere 'en' oppure 'it'")


_VALIDATORI = {
    "github": _valida_github,
    "zenodo": _valida_zenodo,
    "pypi": _valida_pypi,
    "openalex": _valida_openalex,
    "submissions": _valida_submissions,
    "mentions": _valida_mentions,
    "archive": _valida_archive,
    "report": _valida_report,
}


def valida(data: dict) -> Diagnostica:
    """Valida una configurazione TOML già letta.

    Restituisce una :class:`Diagnostica` con tutti gli errori (bloccanti) e gli
    avvisi (non bloccanti) trovati. Non solleva eccezioni e non modifica nulla;
    :func:`apply_config` usa ``diagnostica.errori`` per decidere se applicare.
    """
    diagnostica = Diagnostica()
    if not isinstance(data, dict):
        diagnostica.errori.append(
            "la radice della configurazione deve essere una tabella")
        return diagnostica
    _scansiona_credenziali(data, "", diagnostica)
    _avvisa_chiavi_sconosciute(data, _SEZIONI_NOTE, "", diagnostica)
    for nome, validatore in _VALIDATORI.items():
        if nome not in data:
            continue
        sezione = data[nome]
        if not isinstance(sezione, dict):
            diagnostica.errori.append("%s deve essere una tabella" % nome)
            continue
        _avvisa_chiavi_sconosciute(sezione, _CHIAVI_NOTE[nome], nome, diagnostica)
        validatore(sezione, diagnostica)
    return diagnostica


def normalizza(data: dict) -> ConfigNormalizzata:
    """Riduce una configurazione validata alla forma multi-owner/multi-package.

    ``owners`` e ``packages`` sono sempre liste: la forma 0.1.0 diventa un solo
    gruppo, l'assenza di sezione ricade sui globali correnti (origine
    ``default``). Presuppone :func:`valida` senza errori.
    """
    github = data.get("github")
    if not isinstance(github, dict):
        github = {}
    if "owners" in github:
        owners = [
            GruppoOwner(
                owner=str(gruppo["owner"]).strip(),
                repos=[str(repo).strip() for repo in gruppo["repos"]],
            )
            for gruppo in github["owners"]
        ]
        origine = "multiplo"
    elif "owner" in github or "repos" in github:
        owner = str(github["owner"]).strip() if "owner" in github else OWNER
        if "repos" in github:
            repos = [str(repo).strip() for repo in github["repos"]]
        else:
            repos = list(REPOS)
        owners = [GruppoOwner(owner=owner, repos=repos)]
        origine = "singolo"
    else:
        owners = [GruppoOwner(owner=OWNER, repos=list(REPOS))]
        origine = "default"

    pypi = data.get("pypi")
    if not isinstance(pypi, dict):
        pypi = {}
    if "packages" in pypi:
        packages = [str(nome).strip() for nome in pypi["packages"]]
    elif "package" in pypi:
        packages = [str(pypi["package"]).strip()]
    else:
        packages = [PYPI_PACKAGE]

    return ConfigNormalizzata(owners=owners, packages=packages, origine=origine)


def load_config(path: str) -> dict:
    """Read a TOML configuration file.

    Raises:
        ConfigError: if the file is missing, unreadable, invalid TOML, or the
            root is not a table.
    """
    try:
        with open(path, "rb") as f:
            data = tomllib.load(f)
    except OSError as exc:
        raise ConfigError(
            f"impossibile leggere il file di configurazione {path}: {exc}") from exc
    except tomllib.TOMLDecodeError as exc:
        raise ConfigError(f"TOML non valido in {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ConfigError(
            f"la radice della configurazione deve essere una tabella: {path}")
    return data


def apply_config(data: dict) -> None:
    """Apply a parsed TOML configuration to the module globals.

    First :func:`valida` blocks on errors (``ConfigError``), then
    :func:`normalizza` derives the multi-owner/multi-package views. The 0.1.0
    behaviour is preserved; unknown keys are ignored here (they surface as
    warnings only through :func:`valida`).
    """
    global OWNER, REPOS, OWNERS, GITHUB_GROUPS
    global PYPI_PACKAGE, PYPI_PACKAGES, ZENODO_RECORDS, OPENALEX_MAILTO, ORCID
    global CASI_SOTTOMISSIONE, TERMINI_MENZIONI, ARCHIVE_QUERIES
    global REPORT_TITLE, REPORT_LANGUAGE

    diagnostica = valida(data)
    if diagnostica.errori:
        raise ConfigError(
            "configurazione non valida: " + "; ".join(diagnostica.errori))

    normale = normalizza(data)
    OWNER = normale.owners[0].owner
    REPOS = list(normale.owners[0].repos)
    OWNERS = [gruppo.owner for gruppo in normale.owners]
    GITHUB_GROUPS = [
        {"owner": gruppo.owner, "repos": list(gruppo.repos)}
        for gruppo in normale.owners
    ]
    PYPI_PACKAGE = normale.packages[0]
    PYPI_PACKAGES = list(normale.packages)

    zenodo = data.get("zenodo", {})
    if zenodo and "records" in zenodo:
        ZENODO_RECORDS = [
            (str(item["id"]).strip(), str(item.get("label", "")))
            for item in zenodo["records"]
        ]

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
            REPORT_LANGUAGE = str(report["language"]).lower()
