# -*- coding: utf-8 -*-
"""Viste PyPI, sezione H (F1): download recenti/complessivi (pypistats) e metadati pacchetto.

Estratto 1:1 dalla sezione H del monolite Archivio\\PublishMonitor_v3_20260916.py: stesse chiamate HTTP,
stesso 2o tentativo dopo RETRY_PYPI_SEC secondi, stessi campi. Nessuna stampa, nessun
globale: il testo "1 retry dopo 10 secondi" resta al renderer (flag `retry_avvenuto`).

Contratto col client: `client` e' un n47lens.core.ClientHttp (o un finto
equivalente) con get(url, token=None, params=None, raw_text=False, retry=True,
non_github=False) -> core.Esito.
"""

import time
from dataclasses import dataclass

from . import config
from .core import Esito


@dataclass
class PypiRecentVista:
    esito: Esito
    last_day: int | None = None
    last_week: int | None = None
    last_month: int | None = None
    retry_avvenuto: bool = False


@dataclass
class PypiOverallVista:
    esito: Esito
    totale: int = 0
    date_min: str | None = None
    date_max: str | None = None
    retry_avvenuto: bool = False


@dataclass
class PypiMetaVista:
    esito: Esito
    versione: str | None = None
    requires_python: str | None = None
    upload: str | None = None


def _con_retry(client, url):
    """Chiamata pypistats senza retry interno; su status != 200 unico 2o tentativo dopo 10 s.

    Restituisce (Esito, retry_avvenuto: bool) — come il monolite: il retry avviene per
    qualunque status diverso da 200, anche se il 2o tentativo fallisce.
    """
    esito = client.get(url, non_github=True, retry=False)
    if esito.status != 200:
        time.sleep(config.RETRY_PYPI_SEC)
        return client.get(url, non_github=True, retry=False), True
    return esito, False


def recenti(client, package=None):
    """Statistiche 'recent': ultimo giorno, settimana, mese."""
    pacchetto = package or config.PYPI_PACKAGE
    url = config.PYPISTATS_API + "/" + pacchetto + "/recent"
    esito, retry = _con_retry(client, url)
    vista = PypiRecentVista(esito, retry_avvenuto=retry)
    if esito.ok and isinstance(esito.data, dict):
        dd = esito.data.get("data") or {}
        vista.last_day = dd.get("last_day")
        vista.last_week = dd.get("last_week")
        vista.last_month = dd.get("last_month")
    return vista


def complessivo(client, package=None):
    """Totale complessivo (mirror esclusi): somma dei download e intervallo date."""
    pacchetto = package or config.PYPI_PACKAGE
    url = config.PYPISTATS_API + "/" + pacchetto + "/overall?mirrors=false"
    esito, retry = _con_retry(client, url)
    vista = PypiOverallVista(esito, retry_avvenuto=retry)
    if esito.ok and isinstance(esito.data, dict):
        date_ok = []
        for r in esito.data.get("data") or []:
            if isinstance(r, dict):
                vista.totale += int(r.get("downloads") or 0)
                if r.get("date"):
                    date_ok.append(str(r.get("date")))
        if date_ok:
            vista.date_min = min(date_ok)
            vista.date_max = max(date_ok)
    return vista


def metadati(client, package=None):
    """Metadati del pacchetto dal JSON di pypi.org: versione, requires_python, data upload."""
    pacchetto = package or config.PYPI_PACKAGE
    url = config.PYPI_API + "/" + pacchetto + "/json"
    esito = client.get(url, non_github=True)
    vista = PypiMetaVista(esito)
    if esito.ok and isinstance(esito.data, dict):
        info = esito.data.get("info") or {}
        urls = esito.data.get("urls") or []
        vista.versione = info.get("version")
        vista.requires_python = info.get("requires_python")
        if urls:
            vista.upload = urls[0].get("upload_time_iso_8601") or urls[0].get("upload_time")
    return vista
