# -*- coding: utf-8 -*-
"""Viste Internet Archive, sezione K (F3): ricerca full-text su DOI e titoli del progetto.

advancedsearch.php con query fra virgolette (phrase query) e `fl[]` ripetuto, passato
come lista di tuple per rispettare core.build_url/urlencode senza toccare core.py.
Nessun token, nessuna stampa; struttura inattesa -> viste vuote, num_found None
("risposta inattesa", come nb_hits in hn_api), nessuna eccezione.

Contratto col client: `client` e' un n47lens.core.ClientHttp (o un finto
equivalente) con get(url, token=None, params=None, raw_text=False, retry=True,
non_github=False) -> core.Esito. 429/5xx vengono ritentati da ClientHttp; il timeout
arriva qui come status -1 ed e' un esito non ok (il renderer usa una riga dedicata).
"""

from dataclasses import dataclass, field

from . import config
from .core import Esito


@dataclass
class ArchiveItemVista:
    identifier: str | None = None
    titolo: str | None = None
    data: str | None = None


@dataclass
class ArchiveQueryVista:
    etichetta: str
    query: str
    esito: Esito
    num_found: int | None = None
    items: list = field(default_factory=list)


@dataclass
class ArchiveReportVista:
    viste: list = field(default_factory=list)
    tot_found: int = 0
    tot_items: int = 0


def _testo(valore):
    """Internet Archive a volte restituisce liste: primo elemento, altrimenti il valore."""
    if isinstance(valore, list):
        return valore[0] if valore else None
    return valore


def cerca(client, etichetta, query):
    """Una ricerca advancedsearch; top config.ARCHIVE_TOP gia' applicato."""
    params = [
        ("q", query),
        ("fl[]", "identifier"),
        ("fl[]", "title"),
        ("fl[]", "date"),
        ("rows", config.ARCHIVE_ROWS),
        ("page", 1),
        ("output", "json"),
    ]
    esito = client.get(config.ARCHIVE_API, params=params, non_github=True)
    vista = ArchiveQueryVista(etichetta=etichetta, query=query, esito=esito)
    if not (esito.ok and isinstance(esito.data, dict)):
        return vista
    if esito.data.get("error"):
        return vista
    risposta = esito.data.get("response")
    if not isinstance(risposta, dict):
        return vista
    nf = risposta.get("numFound", 0)
    vista.num_found = nf if isinstance(nf, int) else None
    docs = risposta.get("docs")
    if not isinstance(docs, list):
        return vista
    for doc in docs:
        if len(vista.items) >= config.ARCHIVE_TOP:
            break
        if not isinstance(doc, dict):
            continue
        vista.items.append(ArchiveItemVista(
            identifier=doc.get("identifier"),
            titolo=_testo(doc.get("title")),
            data=_testo(doc.get("date")),
        ))
    return vista


def raccogli(client, queries):
    """Una ArchiveQueryVista per ciascuna coppia (etichetta, query), con i totali."""
    report = ArchiveReportVista()
    for etichetta, query in queries:
        vista = cerca(client, etichetta, query)
        report.viste.append(vista)
        if isinstance(vista.num_found, int):
            report.tot_found += vista.num_found
        report.tot_items += len(vista.items)
    return report
