# -*- coding: utf-8 -*-
"""Viste Ecosyste.ms, sezione K (F3): scheda dei repo e scheda del pacchetto PyPI.

repos.ecosyste.ms per i repo di config.REPOS (stelle, fork, issue, licenza, push,
ultima sincronizzazione) e packages.ecosyste.ms per il pacchetto PyPI (versioni e
adozione: dipendenti). Nessun token, nessuna stampa; letture difensive: campo assente
o payload inatteso -> None (liste vuote per i manutentori).

Contratto col client: `client` e' un n47lens.core.ClientHttp (o un finto
equivalente) con get(url, token=None, params=None, raw_text=False, retry=True,
non_github=False) -> core.Esito. Il 404 significa "non indicizzato su Ecosyste.ms":
la vista torna con esito non ok e campi None (il testo della riga resta al renderer).
"""

from dataclasses import dataclass, field

from . import config
from .core import Esito


@dataclass
class EcoRepoVista:
    esito: Esito
    full_name: str | None = None
    stelle: int | None = None
    fork: int | None = None
    issue_aperte: int | None = None
    licenza: str | None = None
    linguaggio: str | None = None
    push: str | None = None
    sincronizzato: str | None = None


@dataclass
class EcoPacchettoVista:
    esito: Esito
    nome: str | None = None
    versioni: int | None = None
    ultima_versione: str | None = None
    ultima_data: str | None = None
    prima_data: str | None = None
    dipendenti_pacchetti: int | None = None
    dipendenti_repo: int | None = None
    download: int | None = None
    periodo_download: str | None = None
    manutentori: list = field(default_factory=list)


@dataclass
class EcosystemsReportVista:
    repos: list = field(default_factory=list)
    pacchetto: EcoPacchettoVista | None = None


def _licenza(valore):
    """Licenza come stringa: da dict (spdx_id/name/key) o da stringa; altrimenti None."""
    if isinstance(valore, dict):
        valore = valore.get("spdx_id") or valore.get("name") or valore.get("key")
    return valore if isinstance(valore, str) and valore else None


def _manutentori(valore):
    """Nomi dei manutentori: dict (login/name/email) o stringa; scarta le voci vuote."""
    if not isinstance(valore, list):
        return []
    nomi = []
    for m in valore:
        if isinstance(m, dict):
            nome = m.get("login") or m.get("name") or m.get("email")
        else:
            nome = m
        if isinstance(nome, str) and nome:
            nomi.append(nome)
    return nomi


def repo(client, full):
    """Scheda di un repo GitHub su repos.ecosyste.ms (`OWNER/nome`)."""
    url = config.ECOSYSTEMS_REPOS_API + "/hosts/GitHub/repositories/" + full.replace("/", "%2F")
    esito = client.get(url, non_github=True)
    vista = EcoRepoVista(esito)
    if not (esito.ok and isinstance(esito.data, dict)):
        return vista
    d = esito.data
    vista.full_name = d.get("full_name")
    vista.stelle = d.get("stargazers_count")
    vista.fork = d.get("forks_count")
    vista.issue_aperte = d.get("open_issues_count")
    vista.licenza = _licenza(d.get("license"))
    vista.linguaggio = d.get("language")
    vista.push = d.get("pushed_at")
    vista.sincronizzato = d.get("last_synced_at")
    return vista


def pacchetto(client, registry, nome):
    """Scheda di un pacchetto su packages.ecosyste.ms (versioni e conteggi dipendenti)."""
    url = config.ECOSYSTEMS_PACKAGES_API + "/registries/" + registry + "/packages/" + nome
    esito = client.get(url, non_github=True)
    vista = EcoPacchettoVista(esito)
    if not (esito.ok and isinstance(esito.data, dict)):
        return vista
    d = esito.data
    vista.nome = d.get("name") or nome
    vista.versioni = d.get("versions_count")
    vista.ultima_versione = d.get("latest_release_number")
    vista.ultima_data = d.get("latest_release_published_at")
    vista.prima_data = d.get("first_release_published_at")
    vista.dipendenti_pacchetti = d.get("dependent_packages_count")
    vista.dipendenti_repo = d.get("dependent_repos_count")
    vista.download = d.get("downloads")
    vista.periodo_download = d.get("downloads_period")
    vista.manutentori = _manutentori(d.get("maintainers"))
    return vista


def raccogli(client, repos, registry, nome):
    """Un EcoRepoVista per ciascun repo (ordine di config.REPOS) + la scheda pacchetto."""
    report = EcosystemsReportVista()
    for r in repos:
        report.repos.append((r, repo(client, r)))
    if nome:
        report.pacchetto = pacchetto(client, registry, nome)
    return report
