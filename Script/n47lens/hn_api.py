# -*- coding: utf-8 -*-
"""Viste Hacker News, sezione K (F3): menzioni dei termini e link ai repo via Algolia.

Una ricerca per ciascun termine di config.TERMINI_MENZIONI piu' una ricerca "link ai
repo" per URL (restrictSearchableAttributes=url). HN applica typo-tolerance: il filtro
di precisione client-side tiene solo gli hit il cui titolo o URL contiene il termine
(o l'URL github.com/<owner> per la ricerca-URL). Nessuna stampa, nessun token.

Contratto col client: `client` e' un n47lens.core.ClientHttp (o un finto
equivalente) con get(url, token=None, params=None, raw_text=False, retry=True,
non_github=False) -> core.Esito.

Convenzione esiti: 200 regolare -> nb_hits e' il conteggio server (0 = zero hit);
200 con `hits` non lista -> nb_hits resta None ("risposta inattesa"); status != 200
-> esito non ok con voci vuote (il testo della riga resta al renderer).
"""

from dataclasses import dataclass, field

from . import config
from .core import Esito


@dataclass
class HnHitVista:
    objectID: str | None = None
    titolo: str | None = None
    url: str | None = None
    created_at: str | None = None
    punti: int | None = None
    commenti: int | None = None
    autore: str | None = None


@dataclass
class HnVista:
    etichetta: str
    esito: Esito
    nb_hits: int | None = None
    rilevanti: int = 0
    scartati: int = 0
    voci: list = field(default_factory=list)


@dataclass
class HnReportVista:
    viste: list = field(default_factory=list)
    url_vista: HnVista | None = None
    rilevanti_totali: int = 0
    dedup_totali: int = 0


def _rilevante(hit, ago, solo_url):
    """True se il termine compare (minuscolo) nell'URL (ricerca-URL) o in titolo+URL."""
    titolo = hit.get("title") or hit.get("story_title") or ""
    url = hit.get("url") or hit.get("story_url") or ""
    if solo_url:
        return ago in str(url).lower()
    return ago in (str(titolo) + " " + str(url)).lower()


def _voce(hit):
    return HnHitVista(
        objectID=hit.get("objectID"),
        titolo=hit.get("title") or hit.get("story_title"),
        url=hit.get("url") or hit.get("story_url"),
        created_at=hit.get("created_at"),
        punti=hit.get("points"),
        commenti=hit.get("num_comments"),
        autore=hit.get("author"),
    )


def cerca(client, query, restringi_url=False):
    """Una ricerca Algolia; filtro di precisione e top config.HN_TOP gia' applicati."""
    params = [("query", query), ("tags", "story"), ("hitsPerPage", config.HN_HITS)]
    if restringi_url:
        params.append(("restrictSearchableAttributes", "url"))
    esito = client.get(config.HN_API + "/search", params=params, non_github=True)
    vista = HnVista(etichetta=query, esito=esito)
    if not (esito.ok and isinstance(esito.data, dict)):
        return vista
    hits = esito.data.get("hits")
    if not isinstance(hits, list):
        return vista
    nb = esito.data.get("nbHits")
    vista.nb_hits = nb if isinstance(nb, int) else 0
    ago = query.lower()
    for hit in hits:
        if not isinstance(hit, dict):
            continue
        if not _rilevante(hit, ago, restringi_url):
            vista.scartati += 1
            continue
        vista.rilevanti += 1
        if len(vista.voci) < config.HN_TOP:
            vista.voci.append(_voce(hit))
    return vista


def termini(client, lista_termini):
    """Un HnVista per ciascun termine, nello stesso ordine."""
    return [cerca(client, termine) for termine in lista_termini]


def raccogli(client, lista_termini, owner):
    """len(lista_termini) ricerche-termini + 1 ricerca-URL, con totali e dedup objectID.

    rilevanti_totali somma i rilevanti di tutte le ricerche; dedup_totali conta gli
    objectID unici fra le voci mostrate (top HN_TOP), per non contare due volte lo
    stesso post trovato da ricerche diverse.
    """
    report = HnReportVista()
    report.viste = termini(client, lista_termini)
    report.url_vista = cerca(client, "github.com/" + owner, restringi_url=True)
    visti = set()
    for vista in report.viste + [report.url_vista]:
        report.rilevanti_totali += vista.rilevanti
        for voce in vista.voci:
            visti.add(voce.objectID)
    report.dedup_totali = len(visti)
    return report
