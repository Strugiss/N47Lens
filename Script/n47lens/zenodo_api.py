# -*- coding: utf-8 -*-
"""Viste Zenodo, sezione G (F1): 8 record pubblici con statistiche di views/download.

Estratto 1:1 dalla sezione G del monolite Archivio\\PublishMonitor_v3_20260916.py: stesse chiamate HTTP
(stesso URL per record, senza token), stessi campi. Nessuna stampa, nessun globale:
i testi del report restano nel renderer.

Contratto col client: `client` e' un n47lens.core.ClientHttp (o un finto
equivalente) con get(url, token=None, params=None, raw_text=False, retry=True,
non_github=False) -> core.Esito.
"""

from dataclasses import dataclass, field

from . import config
from .core import Esito


@dataclass
class ZenodoVista:
    esito: Esito
    titolo: str | None = None
    pubblicazione: str | None = None
    versione: str | None = None
    views: int | None = None
    uniche: int | None = None
    download: int | None = None
    unici: int | None = None


@dataclass
class ZenodoReportVista:
    viste: list = field(default_factory=list)
    tot_download: int = 0
    tot_views: int = 0
    tot_uniche: int = 0


def record(client, rid):
    """Un record Zenodo pubblico: titolo normalizzato, pubblicazione (fallback su created), stats."""
    esito = client.get(config.ZENODO_API + "/" + rid, non_github=True)
    vista = ZenodoVista(esito)
    if not (esito.ok and isinstance(esito.data, dict)):
        return vista
    md = esito.data.get("metadata") or {}
    stats = esito.data.get("stats") or {}
    titolo = " ".join(str(md.get("title") or "").split())
    vista.titolo = titolo or None
    pubblicazione = md.get("publication_date")
    if not pubblicazione:
        created = esito.data.get("created")
        pubblicazione = str(created)[:10] if created else None
    vista.pubblicazione = pubblicazione
    vista.versione = md.get("version")
    vista.views = stats.get("views")
    vista.uniche = stats.get("unique_views")
    vista.download = stats.get("downloads")
    vista.unici = stats.get("unique_downloads")
    return vista


def raccogli(client):
    """Gli 8 record di config.ZENODO_RECORDS, in ordine, con i totali del monolite."""
    report = ZenodoReportVista()
    for rid, _nome in config.ZENODO_RECORDS:
        vista = record(client, rid)
        report.viste.append(vista)
        if isinstance(vista.download, int):
            report.tot_download += vista.download
        if isinstance(vista.views, int):
            report.tot_views += vista.views
        if isinstance(vista.uniche, int):
            report.tot_uniche += vista.uniche
    return report
