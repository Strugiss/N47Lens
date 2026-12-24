# -*- coding: utf-8 -*-
"""Viste OpenAlex, sezione I (F1): autore per ORCID e citazioni dei DOI Zenodo.

Estratto 1:1 dalla sezione I del monolite Archivio\\PublishMonitor_v3_20260916.py: stesse chiamate HTTP
(stessi URL e parametro mailto), stessi campi. Nessuna stampa, nessun globale: i
testi del report restano nel renderer.

Contratto col client: `client` e' un n47lens.core.ClientHttp (o un finto
equivalente) con get(url, token=None, params=None, raw_text=False, retry=True,
non_github=False) -> core.Esito. `lavoro_per_doi` restituisce None quando OpenAlex
risponde 404 (DOI non indicizzato); per gli altri errori HTTP restituisce un
LavoroVista con esito non ok e `trovato` False (il monolite li stampa come errore).
"""

from dataclasses import dataclass, field

from . import config
from .core import Esito


@dataclass
class AutoreVista:
    esito: Esito
    nome: str | None = None
    lavori: int | None = None
    citazioni: int | None = None
    trovato: bool = False


@dataclass
class LavoroVista:
    esito: Esito
    doi: str | None = None
    titolo: str | None = None
    anno: int | None = None
    citazioni: int | None = None
    trovato: bool = False


@dataclass
class OpenAlexVista:
    autore: AutoreVista | None = None
    voci: list = field(default_factory=list)
    trovati: int = 0
    citazioni_totali: int = 0


def autore(client, orcid):
    """Profilo OpenAlex per ORCID: nome, lavori, citazioni (trovato False se assente)."""
    esito = client.get(config.OPENALEX_API + "/authors", non_github=True,
                       params={"filter": "orcid:" + orcid, "mailto": config.OPENALEX_MAILTO})
    vista = AutoreVista(esito)
    if esito.ok and isinstance(esito.data, dict):
        res = esito.data.get("results") or []
        if res:
            a = res[0]
            vista.nome = a.get("display_name")
            vista.lavori = a.get("works_count")
            vista.citazioni = a.get("cited_by_count")
            vista.trovato = True
    return vista


def lavoro_per_doi(client, doi):
    """Lavoro OpenAlex per DOI: None se 404 (non indicizzato), altrimenti LavoroVista."""
    esito = client.get(config.OPENALEX_API + "/works/https://doi.org/" + doi,
                       non_github=True, params={"mailto": config.OPENALEX_MAILTO})
    if esito.status == 404:
        return None
    vista = LavoroVista(esito, doi=doi)
    if esito.ok and isinstance(esito.data, dict):
        w = esito.data
        titolo = " ".join(str(w.get("title") or "").split())
        vista.titolo = titolo or None
        vista.anno = w.get("publication_year")
        vista.citazioni = w.get("cited_by_count")
        vista.trovato = True
    return vista


def raccogli(client):
    """Autore + un esito per ciascuno dei 7 DOI Zenodo, con trovati e citazioni totali.

    voci = (doi, nome, LavoroVista | None) nello stesso ordine di config.ZENODO_RECORDS;
    None = DOI non ancora indicizzato.
    """
    vista = OpenAlexVista()
    if config.ORCID:
        vista.autore = autore(client, config.ORCID)
    for rid, nome in config.ZENODO_RECORDS:
        doi = "10.5281/zenodo." + rid
        lav = lavoro_per_doi(client, doi)
        vista.voci.append((doi, nome, lav))
        if lav is None or not lav.trovato:
            continue
        vista.trovati += 1
        if isinstance(lav.citazioni, int):
            vista.citazioni_totali += lav.citazioni
    return vista
