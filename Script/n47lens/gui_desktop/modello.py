# -*- coding: utf-8 -*-
"""Modello del form della GUI desktop (D19, D21, D22): zero Tk, zero rete.

`FormConfig` traduce tra i campi guidati della finestra e il dict della
configurazione TOML. Il dict generato da `a_dict` e' completo e
autosufficiente: elenca sempre `zenodo.records`, `pypi`, `openalex`,
`submissions.cases`, `mentions.terms` e `archive.queries` espliciti, quindi
nessun default del laboratorio viene ereditato quando il file e' assente.
Il token non entra mai in `FormConfig` ne' nel TOML.
"""

import copy
import os
from dataclasses import dataclass, field
from pathlib import Path

from .. import config, toml_out

# Etichette italiane delle 11 fasi nell'ordine reale di `runner.esegui`
# (F e' emessa per ultima, dopo la raccolta A-K).
FASI = {
    "A": "Repository GitHub",
    "B": "Sottomissioni",
    "C": "Menzioni GitHub",
    "D": "CI/Actions",
    "E": "Notifiche",
    "G": "Zenodo",
    "H": "PyPI",
    "I": "OpenAlex",
    "J": "CHAOSS",
    "K": "Menzioni esterne",
    "F": "Report",
}
TOTALE_FASI = 11

LINGUE = ("it", "en")


def percorso_config() -> Path:
    """Percorso della configurazione automatica dell'utente (A-7)."""
    return Path.home() / ".config" / "n47lens" / "n47lens.toml"


def scrivi_atomico(path, testo: str) -> None:
    """Scrive un file di testo in modo atomico (temporaneo + `os.replace`)."""
    percorso = Path(path)
    percorso.parent.mkdir(parents=True, exist_ok=True)
    temporaneo = percorso.with_name(percorso.name + ".tmp")
    temporaneo.write_text(testo, encoding="utf-8")
    os.replace(temporaneo, percorso)


def parse_repos(testo) -> list[str]:
    """Un repository per riga; righe vuote e spazi di contorno scartati."""
    return [riga.strip() for riga in str(testo or "").splitlines()
            if riga.strip()]


def parse_zenodo(testo) -> list[tuple[str, str]]:
    """Righe `id` oppure `id | etichetta` -> lista di tuple (id, etichetta)."""
    voci: list[tuple[str, str]] = []
    for riga in str(testo or "").splitlines():
        riga = riga.strip()
        if not riga:
            continue
        if "|" in riga:
            rid, etichetta = riga.split("|", 1)
            voci.append((rid.strip(), etichetta.strip()))
        else:
            voci.append((riga, ""))
    return voci


@dataclass
class FormConfig:
    """Valori del form guidato; nessun token, nessuna credenziale."""

    owner: str = ""
    repos: list[str] = field(default_factory=list)
    zenodo_records: list[tuple[str, str]] = field(default_factory=list)
    pypi_package: str = ""
    lingua: str = "it"

    @classmethod
    def da_dict(cls, data: dict) -> "FormConfig":
        """Costruisce il form da un TOML gia' letto (forma singola, primo gruppo/pacchetto)."""
        github = data.get("github") if isinstance(data, dict) else None
        github = github if isinstance(github, dict) else {}
        owners = github.get("owners")
        if isinstance(owners, list) and owners and isinstance(owners[0], dict):
            gruppo = owners[0]
            owner = str(gruppo.get("owner", "")).strip()
            grepos = gruppo.get("repos")
            repos = ([str(repo).strip() for repo in grepos]
                     if isinstance(grepos, list) else [])
        else:
            owner = str(github.get("owner", "")).strip()
            grepos = github.get("repos")
            repos = ([str(repo).strip() for repo in grepos]
                     if isinstance(grepos, list) else [])
        zenodo = data.get("zenodo") if isinstance(data, dict) else None
        records: list[tuple[str, str]] = []
        if isinstance(zenodo, dict) and isinstance(zenodo.get("records"), list):
            for item in zenodo["records"]:
                if isinstance(item, dict):
                    records.append((str(item.get("id", "")).strip(),
                                    str(item.get("label", "")).strip()))
        pypi = data.get("pypi") if isinstance(data, dict) else None
        pacchetto = ""
        if isinstance(pypi, dict):
            if isinstance(pypi.get("package"), str) and pypi["package"].strip():
                pacchetto = pypi["package"].strip()
            elif isinstance(pypi.get("packages"), list) and pypi["packages"]:
                pacchetto = str(pypi["packages"][0]).strip()
        report = data.get("report") if isinstance(data, dict) else None
        lingua = "it"
        if isinstance(report, dict):
            codice = str(report.get("language", "")).strip().lower()
            if codice in LINGUE:
                lingua = codice
        return cls(owner=owner, repos=repos, zenodo_records=records,
                   pypi_package=pacchetto, lingua=lingua)

    def errori(self) -> list[str]:
        """Messaggi di validazione in italiano (lista vuota se il form e' valido)."""
        errori: list[str] = []
        if not self.owner.strip():
            errori.append("Proprietario GitHub mancante.")
        if not self.repos:
            errori.append("Inserisci almeno un repository.")
        visti: set[str] = set()
        for repo in self.repos:
            nome = str(repo).strip()
            if not nome:
                continue
            if "/" in nome:
                errori.append(
                    'Il repository "%s" non deve contenere "/" '
                    "(indica solo il nome)." % nome)
                continue
            if nome.lower() in visti:
                errori.append('Repository duplicato: "%s".' % nome)
            else:
                visti.add(nome.lower())
        zenodo_visti: set[int] = set()
        for rid, _label in self.zenodo_records:
            ident = str(rid).strip()
            if not ident.isdigit():
                errori.append(
                    'Record Zenodo "%s": l\'id deve essere numerico.' % ident)
                continue
            numero = int(ident)
            if numero in zenodo_visti:
                errori.append('Record Zenodo duplicato: "%s".' % ident)
            else:
                zenodo_visti.add(numero)
        if self.lingua not in LINGUE:
            errori.append('Lingua del report non valida: "%s".' % self.lingua)
        return errori

    def a_dict(self, base: dict | None = None) -> dict:
        """Dict TOML completo e autosufficiente; `base` viene conservato.

        Aggiorna solo `report.title/language`, `github.owner/repos`,
        `zenodo.records`, `pypi`; lascia intatte le altre chiavi di `base`
        (`openalex`, `submissions`, `mentions`, `archive`, `report.output`,
        eventuali sezioni sconosciute).
        """
        out = copy.deepcopy(base) if isinstance(base, dict) else {}

        report = dict(out.get("report") or {})
        report.setdefault("title", "N47Lens")
        report["language"] = self.lingua
        out["report"] = report

        github = dict(out.get("github") or {})
        owners = github.get("owners")
        if isinstance(owners, list) and owners and isinstance(owners[0], dict):
            aggiornati = copy.deepcopy(owners)
            aggiornati[0]["owner"] = self.owner
            aggiornati[0]["repos"] = list(self.repos)
            github["owners"] = aggiornati
        else:
            github["owner"] = self.owner
            github["repos"] = list(self.repos)
        out["github"] = github

        zenodo = dict(out.get("zenodo") or {})
        zenodo["records"] = [{"id": str(rid), "label": str(label)}
                             for rid, label in self.zenodo_records]
        out["zenodo"] = zenodo

        pypi_base = out.get("pypi")
        usa_packages = isinstance(pypi_base, dict) and "packages" in pypi_base
        pypi = dict(pypi_base) if isinstance(pypi_base, dict) else {}
        pypi.pop("package", None)
        pypi.pop("packages", None)
        if usa_packages:
            pypi["packages"] = [self.pypi_package] if self.pypi_package else []
        elif self.pypi_package:
            pypi["package"] = self.pypi_package
        else:
            pypi["packages"] = []
        out["pypi"] = pypi

        openalex = dict(out.get("openalex") or {})
        openalex.setdefault("mailto", "")
        openalex.setdefault("orcid", "")
        out["openalex"] = openalex

        submissions = dict(out.get("submissions") or {})
        submissions.setdefault("cases", [])
        out["submissions"] = submissions

        mentions = dict(out.get("mentions") or {})
        mentions.setdefault("terms", [])
        out["mentions"] = mentions

        archive = dict(out.get("archive") or {})
        archive.setdefault("queries", [])
        out["archive"] = archive
        return out


def apri_file(path) -> dict:
    """Legge e valida un TOML; solleva `config.ConfigError` con gli errori."""
    data = config.load_config(str(path))
    diagnostica = config.valida(data)
    if diagnostica.errori:
        raise config.ConfigError(
            "configurazione non valida: " + "; ".join(diagnostica.errori))
    return data


def rappresentabile(data: dict) -> tuple[bool, str]:
    """True se il form puo' rappresentare il file (al massimo 1 owner e 1 pacchetto)."""
    github = data.get("github") if isinstance(data, dict) else None
    if isinstance(github, dict) and isinstance(github.get("owners"), list) \
            and len(github["owners"]) > 1:
        return (False, "configurazione multi-proprietario: aprila con la GUI web "
                       "o come TOML")
    pypi = data.get("pypi") if isinstance(data, dict) else None
    if isinstance(pypi, dict) and isinstance(pypi.get("packages"), list) \
            and len(pypi["packages"]) > 1:
        return (False, "configurazione multi-pacchetto: aprila con la GUI web "
                       "o come TOML")
    return True, ""


def toml_da_form(form: FormConfig, base: dict | None = None) -> str:
    """Serializza il form (con `base` conservato) in TOML."""
    return toml_out.dumps(form.a_dict(base))
