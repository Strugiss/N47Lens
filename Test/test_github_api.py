# -*- coding: utf-8 -*-
"""Test unitari di n47lens.github_api (F2, sezioni A/B/C + D/E/J del report).

Coprono anagrafica, issue_aperte, release, traffico, ultimo_commit (sezione A),
sottomissione (B), menzioni (C), poi workflow/run/job/log, notifiche e qualita'
(sezioni D/E/J). Tutto con FakeClient in memoria ed Esito finti: ZERO rete,
nessun token reale (solo il segnaposto TOKEN_FINTO).
Eseguibile con `python -m pytest Test\\test_github_api.py -q`.
"""

import os
import sys

import pytest

QUI = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(os.path.dirname(QUI), "Script")
if SCRIPT not in sys.path:
    sys.path.insert(0, SCRIPT)

from n47lens import config, core, github_api

TOKEN_FINTO = "T" * 20
FULL = "Strugiss/N47Lab"
CASO = ("JOSS", "openjournals", "joss-reviews", 11102, "2026-08-07")


class FakeClient:
    """Client finto: risposte per sottostringa di URL (Esito, lista di Esiti o callable).

    Le chiavi piu' lunghe hanno precedenza; senza corrispondenza risponde 404.
    Il token e' un attributo fittizio: nessun token reale entra nei test.
    """

    def __init__(self, risposte=None, rispondi=None, token=TOKEN_FINTO, contatori=None):
        self.token = token
        self.rispondi = rispondi
        self.risposte = dict(risposte or {})
        self.chiamate = []
        self.contatori = contatori if contatori is not None else core.Contatori()

    def get(self, url, token=None, params=None, raw_text=False):
        self.chiamate.append({"url": url, "token": token, "params": params,
                              "raw_text": raw_text})
        if self.rispondi is not None:
            return self.rispondi(url, token, params)
        for chiave in sorted(self.risposte, key=len, reverse=True):
            if chiave in url:
                valore = self.risposte[chiave]
                if callable(valore):
                    return valore(url, token, params)
                if isinstance(valore, list):
                    return valore.pop(0)
                return valore
        return core.Esito(404, {"message": "Not Found"})


def _rispondi_fisso(esito):
    def rispondi(url, token, params):
        return esito
    return rispondi


# ---------------------------------------------------------------- payload realistici

REPO_JSON = {
    "id": 123456789,
    "name": "N47Lab",
    "full_name": FULL,
    "private": False,
    "owner": {"login": "Strugiss"},
    "html_url": "https://github.com/" + FULL,
    "description": "Laboratorio N47Lab: ricerca quantistica",
    "stargazers_count": 7,
    "forks_count": 2,
    "subscribers_count": 3,
    "open_issues_count": 4,
    "created_at": "2026-01-15T10:30:00Z",
    "pushed_at": "2026-09-16T08:00:00Z",
    "visibility": "public",
    "archived": False,
    "default_branch": "main",
    "language": "Python",
}

ISSUE_ITEM = {"number": 12, "title": "Bug nel renderer", "state": "open",
              "user": {"login": "Strugiss"}}
PR_ITEM = {"number": 34, "title": "Fix renderer", "state": "open",
           "user": {"login": "Strugiss"},
           "pull_request": {"url": "https://api.github.com/repos/" + FULL + "/pulls/34"}}

REL_1 = {"tag_name": "v1.0.0", "published_at": "2026-08-01T12:00:00Z",
         "assets": [{"name": "a.zip", "download_count": 5},
                    {"name": "b.zip", "download_count": 3}]}
REL_2 = {"tag_name": "v0.9.0", "published_at": None, "assets": []}

COMMIT_OK = [{"sha": "abc123",
              "commit": {"message": "Fix bug\n\nDettagli lunghi del commit",
                         "committer": {"date": "2026-09-15T19:42:00Z"}}}]

ISS_JSON = {
    "number": 11102,
    "title": "JOSS submission: research-timeline",
    "state": "open",
    "labels": [{"name": "pre-review"}, {"name": "New Submission!"}],
    "created_at": "2026-08-07T10:00:00Z",
    "updated_at": "2026-08-14T18:30:00Z",
    "comments": 4,
    "user": {"login": "Strugiss"},
}

COMMENTI_JSON = [
    {"created_at": "2026-08-07T09:00:00Z", "user": {"login": "editor"},
     "body": "Benvenuto nella review."},
    {"created_at": "2026-08-08T00:00:00Z", "user": {"login": "referee"},
     "body": "Prima richiesta di modifiche."},
    {"created_at": "2026-08-10T12:00:00Z", "user": {"login": "Strugiss"},
     "body": "Risposta con i fix."},
    {"created_at": "2026-08-12T15:30:00Z", "user": {"login": "referee"},
     "body": "Seconda richiesta."},
]


def _item_menzione(fn, num, titolo, pr=False, stato="open",
                   updated="2026-09-01T10:00:00Z"):
    item = {"number": num, "title": titolo, "state": stato, "updated_at": updated,
            "repository_url": "https://api.github.com/repos/" + fn}
    if pr:
        item["pull_request"] = {"url": "https://api.github.com/repos/%s/pulls/%d" % (fn, num)}
    return item


def _rispondi_ricerca(items_issue, items_pr):
    def rispondi(url, token, params):
        q = (params or {}).get("q", "")
        if q.endswith("is:issue"):
            return core.Esito(200, {"total_count": len(items_issue), "items": items_issue})
        if q.endswith("is:pull-request"):
            return core.Esito(200, {"total_count": len(items_pr), "items": items_pr})
        return core.Esito(404, {"message": "query inattesa"})
    return rispondi


# ---------------------------------------------------------------- anagrafica

def test_anagrafica_200():
    fake = FakeClient({"/repos/" + FULL: core.Esito(200, REPO_JSON)})
    vista = github_api.anagrafica(fake, FULL)
    assert vista.esito.ok is True
    assert vista.stelle == 7
    assert vista.fork == 2
    assert vista.watchers == 3
    assert vista.push == "2026-09-16T08:00:00Z"
    assert vista.creato == "2026-01-15T10:30:00Z"
    assert vista.visibilita == "public"
    assert vista.archiviato is False
    assert len(fake.chiamate) == 1
    assert fake.chiamate[0]["url"] == config.GITHUB_API + "/repos/" + FULL
    assert fake.chiamate[0]["token"] == TOKEN_FINTO
    assert fake.chiamate[0]["params"] is None


def test_anagrafica_payload_vuoto():
    fake = FakeClient({"/repos/" + FULL: core.Esito(200, {})})
    vista = github_api.anagrafica(fake, FULL)
    assert vista.esito.ok is True
    assert vista.stelle is None
    assert vista.fork is None
    assert vista.watchers is None
    assert vista.push is None
    assert vista.creato is None
    assert vista.visibilita is None
    assert vista.archiviato is None


def test_anagrafica_payload_non_dict():
    fake = FakeClient({"/repos/" + FULL: core.Esito(200, ["lista", "inattesa"])})
    vista = github_api.anagrafica(fake, FULL)
    assert vista.esito.ok is True
    assert vista.stelle is None and vista.archiviato is None


def test_anagrafica_404():
    fake = FakeClient({"/repos/" + FULL: core.Esito(404, {"message": "Not Found"})})
    vista = github_api.anagrafica(fake, FULL)
    assert vista.esito.ok is False
    assert vista.esito.messaggio == ": Not Found"
    assert vista.stelle is None and vista.fork is None and vista.push is None


# ---------------------------------------------------------------- issue_aperte

def test_issue_aperte_conta_issue_e_pr():
    items = [ISSUE_ITEM, PR_ITEM, dict(ISSUE_ITEM, number=13)]
    fake = FakeClient({"/issues": core.Esito(200, items)})
    vista = github_api.issue_aperte(fake, FULL)
    assert vista.esito.ok is True
    assert vista.n_issue == 2
    assert vista.n_pr == 1
    assert vista.troncato is False
    assert fake.chiamate[0]["url"] == config.GITHUB_API + "/repos/" + FULL + "/issues"
    assert fake.chiamate[0]["params"] == {"state": "open", "per_page": 100}


def test_issue_aperte_lista_vuota():
    fake = FakeClient({"/issues": core.Esito(200, [])})
    vista = github_api.issue_aperte(fake, FULL)
    assert vista.esito.ok is True
    assert (vista.n_issue, vista.n_pr, vista.troncato) == (0, 0, False)


def test_issue_aperte_troncato_a_100():
    items = [dict(PR_ITEM, number=i) for i in range(2)]
    items += [dict(ISSUE_ITEM, number=i) for i in range(2, 100)]
    fake = FakeClient({"/issues": core.Esito(200, items)})
    vista = github_api.issue_aperte(fake, FULL)
    assert vista.troncato is True
    assert vista.n_pr == 2
    assert vista.n_issue == 98


def test_issue_aperte_403():
    fake = FakeClient({"/issues": core.Esito(403, {"message": "Forbidden"})})
    vista = github_api.issue_aperte(fake, FULL)
    assert vista.esito.ok is False
    assert (vista.n_issue, vista.n_pr, vista.troncato) == (0, 0, False)


# ---------------------------------------------------------------- release

def test_release_200_voci_e_download():
    fake = FakeClient({"/releases": core.Esito(200, [REL_1, REL_2])})
    vista = github_api.release(fake, FULL)
    assert vista.esito.ok is True
    assert vista.date == ["2026-08-01T12:00:00Z"]
    assert vista.voci == [("v1.0.0", "2026-08-01T12:00:00Z", 2, 8),
                          ("v0.9.0", None, 0, 0)]
    assert vista.download_totali == 8
    assert fake.chiamate[0]["url"] == config.GITHUB_API + "/repos/" + FULL + "/releases"
    assert fake.chiamate[0]["params"] == {"per_page": 100}


def test_release_asset_mancanti():
    rels = [{"tag_name": "v0.1", "published_at": "2026-07-01T00:00:00Z"},
            {"tag_name": "v0.2", "assets": None},
            {"tag_name": "v0.3", "assets": [{"name": "senza-conteggio"}]}]
    fake = FakeClient({"/releases": core.Esito(200, rels)})
    vista = github_api.release(fake, FULL)
    assert vista.download_totali == 0
    assert [v[3] for v in vista.voci] == [0, 0, 0]
    assert len(vista.voci) == 3


def test_release_lista_vuota():
    fake = FakeClient({"/releases": core.Esito(200, [])})
    vista = github_api.release(fake, FULL)
    assert vista.esito.ok is True
    assert vista.voci == [] and vista.date == []
    assert vista.download_totali == 0


def test_release_429():
    fake = FakeClient({"/releases": core.Esito(429, {"message": "rate limit"})})
    vista = github_api.release(fake, FULL)
    assert vista.esito.ok is False
    assert vista.voci == [] and vista.download_totali == 0


# ---------------------------------------------------------------- traffico

def test_traffico_200():
    fake = FakeClient({"/traffic/views": core.Esito(200, {"count": 120, "uniques": 45})})
    vista = github_api.traffico(fake, FULL, "views")
    assert vista.esito.ok is True
    assert vista.totali == 120
    assert vista.unici == 45
    assert fake.chiamate[0]["url"] == config.GITHUB_API + "/repos/" + FULL + "/traffic/views"
    assert fake.chiamate[0]["params"] == {"per": "day"}


def test_traffico_vuoto():
    fake = FakeClient({"/traffic/clones": core.Esito(200, {})})
    vista = github_api.traffico(fake, FULL, "clones")
    assert vista.esito.ok is True
    assert vista.totali is None and vista.unici is None


def test_traffico_403():
    fake = FakeClient({"/traffic/views": core.Esito(403, {"message": "Forbidden"})})
    vista = github_api.traffico(fake, FULL, "views")
    assert vista.esito.ok is False
    assert vista.totali is None and vista.unici is None


# ---------------------------------------------------------------- ultimo_commit

def test_ultimo_commit_200_prima_riga():
    fake = FakeClient({"/commits": core.Esito(200, COMMIT_OK)})
    vista = github_api.ultimo_commit(fake, FULL)
    assert vista.esito.ok is True
    assert vista.data == "2026-09-15T19:42:00Z"
    assert vista.messaggio == "Fix bug"
    assert fake.chiamate[0]["url"] == config.GITHUB_API + "/repos/" + FULL + "/commits"
    assert fake.chiamate[0]["params"] == {"per_page": 1}


def test_ultimo_commit_lista_vuota():
    fake = FakeClient({"/commits": core.Esito(200, [])})
    vista = github_api.ultimo_commit(fake, FULL)
    assert vista.esito.ok is True
    assert vista.data is None and vista.messaggio is None


def test_ultimo_commit_campi_mancanti():
    fake = FakeClient({"/commits": core.Esito(200, [{}])})
    vista = github_api.ultimo_commit(fake, FULL)
    assert vista.data is None
    assert vista.messaggio == ""
    fake2 = FakeClient({"/commits": core.Esito(200, [{"commit": {"message": None}}])})
    vista2 = github_api.ultimo_commit(fake2, FULL)
    assert vista2.messaggio == ""
    assert vista2.data is None


def test_ultimo_commit_404():
    fake = FakeClient({"/commits": core.Esito(404, {"message": "Not Found"})})
    vista = github_api.ultimo_commit(fake, FULL)
    assert vista.esito.ok is False
    assert vista.data is None and vista.messaggio is None


# ---------------------------------------------------------------- sottomissione

def _fake_sottomissione(esito_issue, esito_commenti):
    return FakeClient({"/issues/11102/comments": esito_commenti,
                       "/issues/11102": esito_issue})


def test_sottomissione_200_base():
    fake = _fake_sottomissione(core.Esito(200, ISS_JSON), core.Esito(200, COMMENTI_JSON))
    vista = github_api.sottomissione(fake, CASO)
    assert vista.esito.ok is True
    assert vista.titolo == "JOSS submission: research-timeline"
    assert vista.stato == "open"
    assert vista.label == ["pre-review", "New Submission!"]
    assert vista.creato == "2026-08-07T10:00:00Z"
    assert vista.aggiornato == "2026-08-14T18:30:00Z"
    assert vista.commenti == 4
    assert vista.commenti_letti == 4
    assert vista.soglia_dt == "2026-08-08T00:00:00+00:00"
    assert len(fake.chiamate) == 2
    assert fake.chiamate[0]["url"] == config.GITHUB_API + "/repos/openjournals/joss-reviews/issues/11102"
    assert fake.chiamate[1]["url"] == fake.chiamate[0]["url"] + "/comments"
    assert fake.chiamate[1]["params"] == {"per_page": 100}


def test_sottomissione_soglia_commenti_nuovi():
    commenti = [
        {"created_at": "2026-08-07T23:59:59Z", "user": {"login": "editor"},
         "body": "stesso giorno della soglia"},
        {"created_at": "2026-08-08T00:00:00Z", "user": {"login": "referee"},
         "body": "esattamente alla soglia"},
        {"created_at": "2026-08-12T15:30:00Z", "user": {"login": "referee"},
         "body": "dopo la soglia"},
    ]
    fake = _fake_sottomissione(core.Esito(200, ISS_JSON), core.Esito(200, commenti))
    vista = github_api.sottomissione(fake, CASO)
    assert vista.nuovi == 2
    assert [c[3] for c in vista.ultimi] == [True, True, False]


def test_sottomissione_ultimi_tre_reverse():
    fake = _fake_sottomissione(core.Esito(200, ISS_JSON), core.Esito(200, COMMENTI_JSON))
    vista = github_api.sottomissione(fake, CASO)
    assert len(vista.ultimi) == 3
    assert [c[0] for c in vista.ultimi] == ["2026-08-12T15:30:00Z",
                                            "2026-08-10T12:00:00Z",
                                            "2026-08-08T00:00:00Z"]
    assert [c[1] for c in vista.ultimi] == ["referee", "Strugiss", "referee"]
    assert vista.nuovi == 3


def test_sottomissione_troncamento_body():
    body = ("parola " * 40).strip()
    atteso = " ".join(body.split())[:160] + "..."
    commenti = [{"created_at": "2026-08-09T00:00:00Z", "user": {"login": "referee"},
                 "body": "  con   spazi\ne\nnewline  "},
                {"created_at": "2026-08-10T00:00:00Z", "user": {"login": "referee"},
                 "body": body}]
    fake = _fake_sottomissione(core.Esito(200, ISS_JSON), core.Esito(200, commenti))
    vista = github_api.sottomissione(fake, CASO)
    testi = {c[0]: c[2] for c in vista.ultimi}
    assert testi["2026-08-09T00:00:00Z"] == "con spazi e newline"
    assert testi["2026-08-10T00:00:00Z"] == atteso
    assert len(testi["2026-08-10T00:00:00Z"]) == 163
    assert testi["2026-08-10T00:00:00Z"].endswith("...")


def test_sottomissione_body_none_e_login_mancante():
    commenti = [{"created_at": "2026-08-09T00:00:00Z", "body": None}]
    fake = _fake_sottomissione(core.Esito(200, ISS_JSON), core.Esito(200, commenti))
    vista = github_api.sottomissione(fake, CASO)
    assert vista.ultimi[0][1] == "-"
    assert vista.ultimi[0][2] == ""
    assert vista.ultimi[0][3] is True


def test_sottomissione_issue_404_nessuna_seconda_chiamata():
    fake = _fake_sottomissione(core.Esito(404, {"message": "Not Found"}),
                               core.Esito(200, COMMENTI_JSON))
    vista = github_api.sottomissione(fake, CASO)
    assert vista.esito.ok is False
    assert vista.titolo is None and vista.commenti_letti == 0
    assert len(fake.chiamate) == 1


def test_sottomissione_commenti_403():
    fake = _fake_sottomissione(core.Esito(200, ISS_JSON),
                               core.Esito(403, {"message": "Forbidden"}))
    vista = github_api.sottomissione(fake, CASO)
    assert vista.esito.ok is True
    assert vista.commenti == 4
    assert vista.esito_commenti.ok is False
    assert vista.commenti_letti == 0
    assert vista.ultimi == [] and vista.nuovi == 0
    assert vista.soglia_dt is None


def test_sottomissione_commenti_vuoti():
    fake = _fake_sottomissione(core.Esito(200, ISS_JSON), core.Esito(200, []))
    vista = github_api.sottomissione(fake, CASO)
    assert vista.commenti_letti == 0
    assert vista.ultimi == [] and vista.nuovi == 0
    assert vista.soglia_dt == "2026-08-08T00:00:00+00:00"


def test_sottomissione_data_invalida():
    commenti = [{"created_at": "non-una-data", "user": {"login": "referee"},
                 "body": "ciao"}]
    fake = _fake_sottomissione(core.Esito(200, ISS_JSON), core.Esito(200, commenti))
    vista = github_api.sottomissione(fake, CASO)
    assert vista.nuovi == 0
    assert vista.ultimi[0][3] is False


# ---------------------------------------------------------------- menzioni

def test_menzioni_doppia_query():
    fake = FakeClient(rispondi=_rispondi_ricerca(
        [_item_menzione("altro/repo", 5, "Cita Strugiss")],
        [_item_menzione("altro/repo2", 9, "Cita Strugiss", pr=True)]))
    vista = github_api.menzioni(fake, "Strugiss")
    assert vista.ok_ricerca is True
    assert vista.termine == "Strugiss"
    assert len(fake.chiamate) == 2
    assert all(c["url"] == config.GITHUB_API + "/search/issues" for c in fake.chiamate)
    assert fake.chiamate[0]["params"] == {"q": "Strugiss is:issue", "per_page": 20,
                                          "sort": "updated", "order": "desc"}
    assert fake.chiamate[1]["params"] == {"q": "Strugiss is:pull-request", "per_page": 20,
                                          "sort": "updated", "order": "desc"}
    assert vista.totale == 2
    assert vista.esterni_count == 2
    assert [(v[0], v[1], v[2]) for v in vista.voci] == [("altro/repo", "Issue", 5),
                                                        ("altro/repo2", "PR", 9)]
    assert vista.altri == 0


def test_menzioni_filtro_owner():
    fake = FakeClient(rispondi=_rispondi_ricerca(
        [_item_menzione(FULL, 1, "repo dell'owner"),
         _item_menzione("esterno/repo", 2, "repo esterno")],
        [_item_menzione("Strugiss/TriviumCAD", 3, "altro repo owner", pr=True)]))
    vista = github_api.menzioni(fake, "Strugiss")
    assert vista.totale == 3
    assert vista.esterni_count == 1
    assert len(vista.voci) == 1
    assert vista.voci[0][0] == "esterno/repo"


def test_menzioni_dedup_stessa_voce_in_due_query():
    item = _item_menzione("esterno/repo", 7, "stessa voce")
    item_pr = dict(item, pull_request={"url": "https://api.github.com/repos/esterno/repo/pulls/7"})
    fake = FakeClient(rispondi=_rispondi_ricerca([item], [item_pr]))
    vista = github_api.menzioni(fake, "Strugiss")
    assert vista.totale == 2
    assert vista.esterni_count == 2
    assert len(vista.voci) == 1
    assert vista.altri == 0


def test_menzioni_cap_10_voci():
    fake = FakeClient(rispondi=_rispondi_ricerca(
        [_item_menzione("esterno/r%d" % i, i, "voce numero %d" % i) for i in range(1, 11)],
        [_item_menzione("esterno/r11", 11, "voce numero 11", pr=True),
         _item_menzione("esterno/r12", 12, "voce numero 12", pr=True)]))
    vista = github_api.menzioni(fake, "Strugiss")
    assert vista.totale == 12
    assert vista.esterni_count == 12
    assert len(vista.voci) == 10
    assert vista.altri == 1
    assert [v[2] for v in vista.voci] == list(range(1, 11))


def test_menzioni_titolo_troncato_a_90():
    titolo = "  Un   titolo\nmolto   lungo " + "x" * 100
    atteso = " ".join(titolo.split())[:90]
    fake = FakeClient(rispondi=_rispondi_ricerca([_item_menzione("esterno/repo", 1, titolo)], []))
    vista = github_api.menzioni(fake, "Strugiss")
    assert vista.voci[0][3] == atteso
    assert len(vista.voci[0][3]) == 90


def test_menzioni_entrambe_ko():
    fake = FakeClient(rispondi=_rispondi_ricerca_ko(403, 429))
    vista = github_api.menzioni(fake, "Strugiss")
    assert vista.ok_ricerca is False
    assert len(vista.errori) == 2
    assert [e[0] for e in vista.errori] == ["is:issue", "is:pull-request"]
    assert [e[1].status for e in vista.errori] == [403, 429]
    assert vista.totale == 0
    assert vista.esterni_count == 0
    assert vista.voci == [] and vista.altri == 0


def test_menzioni_una_ko():
    fake = FakeClient(rispondi=_rispondi_ricerca_ko(403, 200))
    vista = github_api.menzioni(fake, "Strugiss")
    assert vista.ok_ricerca is True
    assert len(vista.errori) == 1
    assert vista.errori[0][0] == "is:issue"
    assert vista.totale == 1
    assert len(vista.voci) == 1


def _rispondi_ricerca_ko(status_issue, status_pr):
    def rispondi(url, token, params):
        q = (params or {}).get("q", "")
        if q.endswith("is:issue"):
            return core.Esito(status_issue, {"message": "errore issue"})
        if q.endswith("is:pull-request"):
            if status_pr == 200:
                return core.Esito(200, {"items": [_item_menzione("esterno/repo", 1, "ok")]})
            return core.Esito(status_pr, {"message": "errore pr"})
        return core.Esito(404, {"message": "query inattesa"})
    return rispondi


def test_menzioni_payload_non_dict():
    def rispondi(url, token, params):
        return core.Esito(200, ["lista", "inattesa"])
    fake = FakeClient(rispondi=rispondi)
    vista = github_api.menzioni(fake, "Strugiss")
    assert vista.ok_ricerca is True
    assert vista.totale == 0
    assert vista.voci == [] and vista.altri == 0


def test_menzioni_item_senza_repository_url():
    item = {"number": 9, "title": "senza repo url", "state": "open",
            "updated_at": "2026-09-01T10:00:00Z"}
    fake = FakeClient(rispondi=_rispondi_ricerca([item], []))
    vista = github_api.menzioni(fake, "Strugiss")
    assert vista.esterni_count == 1
    assert vista.voci[0][0] == ""
    assert vista.voci[0][1] == "Issue"


# ---------------------------------------------------------------- trasversalI

def test_viste_senza_token():
    viste = []
    viste.append(github_api.anagrafica(
        FakeClient({"/repos/": core.Esito(200, REPO_JSON)}), FULL))
    viste.append(github_api.issue_aperte(
        FakeClient({"/issues": core.Esito(200, [ISSUE_ITEM])}), FULL))
    viste.append(github_api.release(
        FakeClient({"/releases": core.Esito(200, [REL_1])}), FULL))
    viste.append(github_api.traffico(
        FakeClient({"/traffic/views": core.Esito(200, {"count": 1, "uniques": 1})}),
        FULL, "views"))
    viste.append(github_api.ultimo_commit(
        FakeClient({"/commits": core.Esito(200, COMMIT_OK)}), FULL))
    viste.append(github_api.sottomissione(
        _fake_sottomissione(core.Esito(200, ISS_JSON), core.Esito(200, COMMENTI_JSON)), CASO))
    fake_men = FakeClient(rispondi=_rispondi_ricerca([_item_menzione("esterno/repo", 1, "t")], []))
    viste.append(github_api.menzioni(fake_men, "Strugiss"))
    for vista in viste:
        assert TOKEN_FINTO not in repr(vista)


@pytest.mark.parametrize("status", [404, 403, 429])
def test_status_non_ok_senza_crash(status):
    fake = FakeClient(rispondi=_rispondi_fisso(core.Esito(status, {"message": "errore"})))
    ana = github_api.anagrafica(fake, FULL)
    iss = github_api.issue_aperte(fake, FULL)
    rel = github_api.release(fake, FULL)
    tra = github_api.traffico(fake, FULL, "views")
    com = github_api.ultimo_commit(fake, FULL)
    sot = github_api.sottomissione(fake, CASO)
    men = github_api.menzioni(fake, "Strugiss")
    for vista in (ana, iss, rel, tra, com, sot):
        assert vista.esito.ok is False
        assert vista.esito.status == status
    assert men.ok_ricerca is False
    assert len(men.errori) == 2
    assert all(e[1].status == status for e in men.errori)
    assert ana.stelle is None and rel.voci == [] and tra.totali is None
    assert com.data is None and sot.titolo is None and men.voci == []
    assert all(c["token"] == TOKEN_FINTO for c in fake.chiamate)


# ---------------------------------------------------------------- workflow (D)

WFS_JSON = {
    "total_count": 2,
    "workflows": [
        {"id": 99, "name": "CI", "path": ".github/workflows/ci.yml", "state": "active"},
        {"id": 100, "name": "Docs", "path": ".github/workflows/docs.yml",
         "state": "disabled_manually"},
    ],
}


def test_workflow_200_lista():
    fake = FakeClient({"/actions/workflows": core.Esito(200, WFS_JSON)})
    viste = github_api.workflow(fake, FULL)
    assert len(viste) == 2
    assert [v.nome for v in viste] == ["CI", "Docs"]
    assert [v.path for v in viste] == [".github/workflows/ci.yml",
                                       ".github/workflows/docs.yml"]
    assert [v.stato for v in viste] == ["active", "disabled_manually"]
    assert [v.id for v in viste] == [99, 100]
    assert all(v.esito.ok for v in viste)
    assert fake.chiamate[0]["url"] == config.GITHUB_API + "/repos/" + FULL + "/actions/workflows"
    assert fake.chiamate[0]["params"] == {"per_page": 100}
    assert fake.chiamate[0]["token"] == TOKEN_FINTO


def test_workflow_payload_vuoto_o_non_dict():
    fake = FakeClient({"/actions/workflows": core.Esito(200, {})})
    assert github_api.workflow(fake, FULL) == []
    fake2 = FakeClient({"/actions/workflows": core.Esito(200, ["lista", "inattesa"])})
    assert github_api.workflow(fake2, FULL) == []
    fake3 = FakeClient({"/actions/workflows": core.Esito(200, {"workflows": None})})
    assert github_api.workflow(fake3, FULL) == []


def test_workflow_errore_segnaposto():
    fake = FakeClient({"/actions/workflows": core.Esito(403, {"message": "Forbidden"})})
    viste = github_api.workflow(fake, FULL)
    assert len(viste) == 1
    assert viste[0].esito.status == 403
    assert viste[0].nome is None and viste[0].id is None


# ---------------------------------------------------------------- run recenti (D)

RUN_1 = {"run_number": 12, "name": "CI", "head_branch": "main", "conclusion": "success",
         "status": "completed", "created_at": "2026-09-10T10:00:00Z", "id": 501}
RUN_2 = {"run_number": 11, "name": "CI", "head_branch": "main", "conclusion": None,
         "status": "in_progress", "created_at": "2026-09-09T10:00:00Z", "id": 500}


def test_run_recenti_n_default_2():
    fake = FakeClient({"/actions/workflows/99/runs":
                       core.Esito(200, {"workflow_runs": [RUN_1, RUN_2]})})
    viste = github_api.run_recenti(fake, FULL, 99)
    assert len(viste) == 2
    assert fake.chiamate[0]["params"] == {"per_page": 2}
    assert fake.chiamate[0]["url"] == (config.GITHUB_API + "/repos/" + FULL +
                                       "/actions/workflows/99/runs")


def test_run_recenti_n_custom_e_ordine():
    fake = FakeClient({"/actions/workflows/99/runs":
                       core.Esito(200, {"workflow_runs": [RUN_1, RUN_2]})})
    viste = github_api.run_recenti(fake, FULL, 99, n=5)
    assert fake.chiamate[0]["params"] == {"per_page": 5}
    assert [v.numero for v in viste] == [12, 11]
    assert [v.id for v in viste] == [501, 500]
    assert [v.nome for v in viste] == ["CI", "CI"]
    assert [v.branch for v in viste] == ["main", "main"]
    assert [v.creato for v in viste] == ["2026-09-10T10:00:00Z", "2026-09-09T10:00:00Z"]


def test_run_recenti_conclusione_fallback():
    fake = FakeClient({"/runs": core.Esito(200, {"workflow_runs": [RUN_1, RUN_2]})})
    viste = github_api.run_recenti(fake, FULL, 99)
    assert viste[0].conclusione == "success"
    assert viste[1].conclusione == "in_progress"


def test_run_recenti_errore_segnaposto():
    fake = FakeClient({"/runs": core.Esito(404, {"message": "Not Found"})})
    viste = github_api.run_recenti(fake, FULL, 99)
    assert len(viste) == 1
    assert viste[0].esito.status == 404
    assert viste[0].nome is None and viste[0].numero is None


def test_run_recenti_payload_non_dict():
    fake = FakeClient({"/runs": core.Esito(200, ["lista", "inattesa"])})
    assert github_api.run_recenti(fake, FULL, 99) == []


# ---------------------------------------------------------------- job falliti (D)

JOBS_JSON = {
    "total_count": 3,
    "jobs": [
        {"id": 7, "name": "test (3.11)", "conclusion": "failure",
         "steps": [{"name": "checkout", "conclusion": "success"},
                   {"name": "pytest", "conclusion": "failure"},
                   {"name": "coverage", "conclusion": "failure"}]},
        {"id": 8, "name": "docs", "conclusion": "success", "steps": []},
        {"id": 9, "name": "lint", "conclusion": "cancelled",
         "steps": [{"name": "ruff", "conclusion": "failure"}]},
    ],
}


def test_job_falliti_filtra_e_primo_step():
    fake = FakeClient({"/actions/runs/501/jobs": core.Esito(200, JOBS_JSON)})
    viste = github_api.job_falliti(fake, FULL, 501)
    assert len(viste) == 1
    assert viste[0].nome == "test (3.11)"
    assert viste[0].step == "pytest"
    assert viste[0].id == 7
    assert viste[0].esito.ok is True
    assert fake.chiamate[0]["url"] == config.GITHUB_API + "/repos/" + FULL + "/actions/runs/501/jobs"
    assert fake.chiamate[0]["params"] == {"per_page": 100}


def test_job_falliti_step_trattino_o_none():
    jobs = {"jobs": [
        {"id": 1, "name": "a", "conclusion": "failure"},
        {"id": 2, "name": "b", "conclusion": "failure",
         "steps": [{"name": "x", "conclusion": "success"}]},
        {"id": 3, "name": "c", "conclusion": "failure",
         "steps": [{"conclusion": "failure"}]},
    ]}
    fake = FakeClient({"/jobs": core.Esito(200, jobs)})
    viste = github_api.job_falliti(fake, FULL, 1)
    assert [v.id for v in viste] == [1, 2, 3]
    assert [v.step for v in viste] == ["-", "-", None]


def test_job_falliti_errore_segnaposto():
    fake = FakeClient({"/jobs": core.Esito(500, {"message": "errore"})})
    viste = github_api.job_falliti(fake, FULL, 1)
    assert len(viste) == 1
    assert viste[0].esito.status == 500
    assert viste[0].nome is None


def test_job_falliti_payload_non_dict():
    fake = FakeClient({"/jobs": core.Esito(200, {"jobs": None})})
    assert github_api.job_falliti(fake, FULL, 1) == []
    fake2 = FakeClient({"/jobs": core.Esito(200, ["x"])})
    assert github_api.job_falliti(fake2, FULL, 1) == []


# ---------------------------------------------------------------- log job (D)

def test_log_job_raw_text_e_url():
    cont = core.Contatori()
    fake = FakeClient({"/actions/jobs/42/logs": core.Esito(200, "riga di log")},
                      contatori=cont)
    esito = github_api.log_job(fake, FULL, 42)
    assert esito.ok is True
    assert esito.data == "riga di log"
    assert fake.chiamate[0]["url"] == config.GITHUB_API + "/repos/" + FULL + "/actions/jobs/42/logs"
    assert fake.chiamate[0]["raw_text"] is True
    assert fake.chiamate[0]["params"] is None
    assert fake.chiamate[0]["token"] == TOKEN_FINTO
    assert cont.log_scaricati == 1


def test_log_job_cap_max_log():
    cont = core.Contatori()
    fake = FakeClient(rispondi=_rispondi_fisso(core.Esito(200, "testo")), contatori=cont)
    for _ in range(config.MAX_LOG):
        esito = github_api.log_job(fake, FULL, 1)
        assert esito is not None and esito.ok is True
    n_chiamate = len(fake.chiamate)
    assert cont.log_scaricati == config.MAX_LOG
    assert github_api.log_job(fake, FULL, 1) is None
    assert len(fake.chiamate) == n_chiamate


def test_log_job_errore_http_consuma_cap():
    cont = core.Contatori()
    fake = FakeClient({"/logs": core.Esito(404, {"message": "Not Found"})}, contatori=cont)
    esito = github_api.log_job(fake, FULL, 1)
    assert esito is not None and esito.status == 404
    assert cont.log_scaricati == 1


# ---------------------------------------------------------------- primo errore (D)

def test_primo_errore_marker_prioritario():
    testo = "Error: primo\n##[error]  boom  \nultima riga"
    assert github_api.primo_errore(testo) == "boom"


def test_primo_errore_inizio_riga():
    assert github_api.primo_errore("tutto ok\nERROR: manca file\nfine") == "ERROR: manca file"
    assert github_api.primo_errore("failed to connect") == "failed to connect"
    assert github_api.primo_errore("  error: dopo spazi  ") == "error: dopo spazi"
    assert github_api.primo_errore("avvio\nFailure: test rotto\nfine") == "Failure: test rotto"


def test_primo_errore_sottostringhe():
    assert github_api.primo_errore("step\nQualcosa e' FAILED qui\nfine") == "Qualcosa e' FAILED qui"
    assert github_api.primo_errore("x\ncolpo Error: grave\ny") == "colpo Error: grave"


def test_primo_errore_ultima_riga():
    assert github_api.primo_errore("riga uno\nriga due\n") == "riga due"
    assert github_api.primo_errore("solo una") == "solo una"
    assert github_api.primo_errore("Step failed: no\nultima") == "ultima"


def test_primo_errore_vuoto():
    assert github_api.primo_errore("") == "(log vuoto)"
    assert github_api.primo_errore("   \n \n") == "(log vuoto)"


@pytest.mark.parametrize("testo", [None, 123, {"a": 1}, ["x"], b"bytes"])
def test_primo_errore_non_testuale(testo):
    assert github_api.primo_errore(testo) == "(log non testuale)"


def test_primo_errore_tronca_200():
    lungo = "##[error]" + "x" * 300
    assert github_api.primo_errore(lungo) == "x" * 200
    normale = "e" * 300
    assert github_api.primo_errore(normale) == "e" * 200


def test_primo_errore_cap_2mb():
    testo = "x" * 2000000 + "\n##[error]tardi"
    assert github_api.primo_errore(testo) == "x" * 200


# ---------------------------------------------------------------- notifiche (E)

NOTIF_JSON = [
    {"unread": True, "updated_at": "2026-09-10T08:00:00Z",
     "subject": {"title": "Issue  vecchia", "type": "Issue"},
     "repository": {"full_name": "esterno/repo"}},
    {"unread": False, "updated_at": "2026-09-12T08:00:00Z",
     "subject": {"title": "  PR   nuova\ncon a capo ", "type": "PullRequest"},
     "repository": {"full_name": FULL}},
    {"unread": True, "updated_at": "2026-09-14T08:00:00Z", "subject": None},
]

TOKEN_NOTIF = "N" * 15


@pytest.mark.parametrize("token_notif", [None, ""])
def test_notifiche_token_assente(token_notif):
    fake = FakeClient({"/notifications": core.Esito(200, NOTIF_JSON)})
    vista = github_api.notifiche(fake, token_notif)
    assert vista.esito_accesso == "assente"
    assert vista.esito is None
    assert vista.totale == 0 and vista.voci == []
    assert fake.chiamate == []


@pytest.mark.parametrize("status", [401, 403])
def test_notifiche_401_403_distinti(status):
    fake = FakeClient({"/notifications": core.Esito(status, {"message": "no"})})
    vista = github_api.notifiche(fake, TOKEN_NOTIF)
    assert vista.esito_accesso == "HTTP %d" % status
    assert vista.esito.status == status
    assert vista.totale == 0 and vista.voci == []
    assert fake.chiamate[0]["token"] == TOKEN_NOTIF
    assert fake.chiamate[0]["params"] == {"all": "true", "per_page": 50}


def test_notifiche_200_ordina_e_campi():
    fake = FakeClient({"/notifications": core.Esito(200, NOTIF_JSON)})
    vista = github_api.notifiche(fake, TOKEN_NOTIF)
    assert vista.esito_accesso == "OK"
    assert vista.totale == 3
    assert vista.non_lette == 2
    assert [v[4] for v in vista.voci] == ["2026-09-14T08:00:00Z",
                                          "2026-09-12T08:00:00Z",
                                          "2026-09-10T08:00:00Z"]
    assert vista.voci[0] == ("NUOVA", None, "", "-", "2026-09-14T08:00:00Z")
    assert vista.voci[1] == ("letta", "PullRequest", "PR nuova con a capo", FULL,
                            "2026-09-12T08:00:00Z")
    assert vista.voci[2] == ("NUOVA", "Issue", "Issue vecchia", "esterno/repo",
                            "2026-09-10T08:00:00Z")


def test_notifiche_titolo_troncato_a_80():
    notif = [{"unread": False, "updated_at": "2026-09-12T08:00:00Z",
              "subject": {"title": "x" * 100, "type": "Issue"},
              "repository": {"full_name": FULL}}]
    fake = FakeClient({"/notifications": core.Esito(200, notif)})
    vista = github_api.notifiche(fake, TOKEN_NOTIF)
    assert vista.voci[0][2] == "x" * 80
    assert len(vista.voci[0][2]) == 80


def test_notifiche_200_vuote():
    fake = FakeClient({"/notifications": core.Esito(200, [])})
    vista = github_api.notifiche(fake, TOKEN_NOTIF)
    assert vista.esito_accesso == "OK"
    assert vista.totale == 0 and vista.non_lette == 0 and vista.voci == []


def test_notifiche_risposta_inattesa():
    fake = FakeClient({"/notifications": core.Esito(200, {"message": "non lista"})})
    vista = github_api.notifiche(fake, TOKEN_NOTIF)
    assert vista.esito_accesso == "risposta inattesa"
    assert vista.totale == 0 and vista.voci == []


def test_notifiche_altro_status_generico():
    fake = FakeClient({"/notifications": core.Esito(429, {"message": "rate limit"})})
    vista = github_api.notifiche(fake, TOKEN_NOTIF)
    assert vista.esito_accesso == "HTTP 429"


def test_notifiche_updated_at_mancante_va_in_fondo():
    notif = [{"unread": True, "subject": {"title": "senza data", "type": "Issue"}},
             NOTIF_JSON[2]]
    fake = FakeClient({"/notifications": core.Esito(200, notif)})
    vista = github_api.notifiche(fake, TOKEN_NOTIF)
    assert [v[4] for v in vista.voci] == ["2026-09-14T08:00:00Z", None]


# ---------------------------------------------------------------- bus factor (J)

def test_bus_factor_vuoto():
    vista = github_api.bus_factor([])
    assert vista.n == 0 and vista.parziale is False
    assert vista.top_login is None and vista.top_commit == 0 and vista.top_quota == 0.0
    assert github_api.bus_factor(None).n == 0


def test_bus_factor_normale():
    vista = github_api.bus_factor([{"login": "Strugiss", "contributions": 50},
                                   {"login": "altro", "contributions": 30},
                                   {"login": "terzo", "contributions": 20}])
    assert vista.n == 3
    assert vista.parziale is False
    assert vista.top_login == "Strugiss"
    assert vista.top_commit == 50
    assert vista.top_quota == 50.0


def test_bus_factor_100_parziale():
    contribs = [{"login": "u%d" % i, "contributions": 1} for i in range(100)]
    vista = github_api.bus_factor(contribs)
    assert vista.n == 100 and vista.parziale is True
    assert vista.top_quota == 1.0


def test_bus_factor_contributi_mancanti():
    vista = github_api.bus_factor([{"login": "a", "contributions": None},
                                   {"login": "b"}])
    assert vista.n == 2
    assert vista.top_login == "a" and vista.top_commit == 0 and vista.top_quota == 0.0
    vista2 = github_api.bus_factor([{"login": "a", "contributions": -5},
                                    {"login": "b", "contributions": 5}])
    assert vista2.top_login == "b" and vista2.top_commit == 5


# ---------------------------------------------------------------- frequenza release (J)

def test_frequenza_release_vuota():
    for date in ([], None, ["non-data", "nemmeno"]):
        vista = github_api.frequenza_release(date)
        assert vista.n == 0
        assert vista.media_sec is None and vista.min_sec is None and vista.max_sec is None


def test_frequenza_release_una_data():
    vista = github_api.frequenza_release(["2026-08-01T12:00:00Z"])
    assert vista.n == 1
    assert vista.media_sec is None and vista.min_sec is None and vista.max_sec is None


def test_frequenza_release_due_date():
    vista = github_api.frequenza_release(["2026-08-01T12:00:00Z",
                                          "2026-08-03T12:00:00Z",
                                          "2026-08-04T00:00:00Z"])
    assert vista.n == 3
    assert vista.media_sec == 108000.0
    assert vista.min_sec == 43200.0
    assert vista.max_sec == 172800.0


def test_frequenza_release_date_invalide_mescolate():
    vista = github_api.frequenza_release(["2026-08-01T12:00:00Z", "boh",
                                          None, "2026-08-03T12:00:00Z"])
    assert vista.n == 2
    assert vista.media_sec == 172800.0
    assert vista.min_sec == vista.max_sec == 172800.0
    vista2 = github_api.frequenza_release(["2026-08-01T12:00:00Z", "boh"])
    assert vista2.n == 1 and vista2.media_sec is None


def test_frequenza_release_ordina_date():
    vista = github_api.frequenza_release(["2026-08-03T12:00:00Z",
                                          "2026-08-01T12:00:00Z"])
    assert vista.n == 2
    assert vista.media_sec == 172800.0
    assert vista.min_sec == 172800.0 and vista.max_sec == 172800.0


# ---------------------------------------------------------------- chaoss (J)

CH1 = {"number": 1, "title": "  Prima   issue\ncon a capo  ", "state": "closed",
       "created_at": "2026-08-01T00:00:00Z", "user": {"login": "Strugiss"}}
CH2 = {"number": 2, "title": "Seconda issue", "state": "open",
       "created_at": "2026-08-02T00:00:00Z", "user": {"login": "Strugiss"}}
CH3 = {"number": 3, "title": "Terza issue", "state": "closed",
       "created_at": "2026-08-03T00:00:00Z", "user": {"login": "Strugiss"}}
CH4 = {"number": 4, "title": "Quarta issue", "state": "open",
       "created_at": "2026-08-04T00:00:00Z", "user": {"login": "Strugiss"}}
CH_PR = {"number": 5, "title": "PR travestita", "state": "open",
         "created_at": "2026-08-05T00:00:00Z", "user": {"login": "Strugiss"},
         "pull_request": {"url": "https://api.github.com/repos/" + FULL + "/pulls/5"}}

CONTRIB = [{"login": "Strugiss", "contributions": 90},
           {"login": "altro", "contributions": 10}]

COMMENTI_CH = {
    1: [{"user": {"login": "referee"}, "created_at": "2026-08-03T00:00:00Z"}],
    2: [{"user": {"login": "Strugiss"}, "created_at": "2026-08-02T12:00:00Z"},
        {"user": {"login": "referee"}, "created_at": "2026-08-05T00:00:00Z"}],
    3: [{"user": {"login": "Strugiss"}, "created_at": "2026-08-04T00:00:00Z"}],
    4: [],
}


def _rispondi_chaoss(contributors, issues, commenti=None, stato_commenti=None):
    commenti = commenti or {}
    stato_commenti = stato_commenti or {}

    def rispondi(url, token, params):
        if "/comments" in url:
            num = int(url.split("/issues/")[1].split("/")[0])
            if num in stato_commenti:
                return core.Esito(stato_commenti[num], {"message": "errore"})
            return core.Esito(200, commenti.get(num, []))
        if "/contributors" in url:
            return core.Esito(200, contributors)
        if "/issues" in url:
            return core.Esito(200, issues)
        return core.Esito(404, {"message": "url inattesa"})
    return rispondi


def test_chaoss_zero_issue():
    fake = FakeClient(rispondi=_rispondi_chaoss(CONTRIB, []))
    vista = github_api.chaoss(fake, FULL, ["2026-08-01T00:00:00Z", "2026-08-02T00:00:00Z"])
    assert vista.esito.ok is True and vista.esito_issue.ok is True
    assert vista.totali == 0 and vista.chiuse == 0
    assert vista.closure_ratio is None
    assert vista.campione == 0
    assert vista.tempo_mediano_sec is None
    assert vista.prima_num is None and vista.prima_data is None
    assert vista.bus_factor.n == 2
    assert vista.frequenza.n == 2
    assert len(fake.chiamate) == 2


def test_chaoss_closure_e_pr_filtrate():
    fake = FakeClient(rispondi=_rispondi_chaoss(CONTRIB, [CH1, CH2, CH_PR, CH3, CH4]))
    vista = github_api.chaoss(fake, FULL, [])
    assert vista.totali == 4
    assert vista.chiuse == 2
    assert vista.closure_ratio == 50.0
    assert vista.parziale is False
    assert fake.chiamate[1]["url"] == config.GITHUB_API + "/repos/" + FULL + "/issues"
    assert fake.chiamate[1]["params"] == {"state": "all", "per_page": 100,
                                          "sort": "created", "direction": "asc"}


def test_chaoss_mediana_senza_risposta_e_prima():
    fake = FakeClient(rispondi=_rispondi_chaoss(CONTRIB, [CH1, CH2, CH3, CH4], COMMENTI_CH))
    vista = github_api.chaoss(fake, FULL, [])
    assert vista.campione == 4
    assert vista.tempo_mediano_sec == 216000.0
    assert vista.senza_risposta == 2
    assert vista.prima_num == 1
    assert vista.prima_data == "2026-08-01T00:00:00Z"
    assert vista.prima_titolo == "Prima issue con a capo"
    assert vista.prima_tempo_sec == 172800.0
    assert vista.bus_factor.top_login == "Strugiss"
    assert vista.bus_factor.top_quota == 90.0


def test_chaoss_campione_max_10():
    issues = [{"number": i, "title": "Issue %d" % i,
               "state": "closed" if i % 2 else "open",
               "created_at": "2026-08-01T00:00:00Z", "user": {"login": "Strugiss"}}
              for i in range(1, 101)]
    fake = FakeClient(rispondi=_rispondi_chaoss([{"login": "Strugiss", "contributions": 100}],
                                                issues))
    vista = github_api.chaoss(fake, FULL, [])
    assert vista.totali == 100 and vista.parziale is True
    assert vista.chiuse == 50 and vista.closure_ratio == 50.0
    assert vista.campione == config.MAX_ISSUE_CAMPIONE == 10
    assert vista.senza_risposta == 10
    assert vista.tempo_mediano_sec is None
    assert sum(1 for c in fake.chiamate if "/comments" in c["url"]) == 10
    assert vista.bus_factor.n == 1 and vista.bus_factor.top_quota == 100.0


def test_chaoss_commenti_errore_salta():
    fake = FakeClient(rispondi=_rispondi_chaoss(CONTRIB, [CH1, CH2, CH3, CH4],
                                                COMMENTI_CH, stato_commenti={4: 403}))
    vista = github_api.chaoss(fake, FULL, [])
    assert vista.tempo_mediano_sec == 216000.0
    assert vista.senza_risposta == 1


def test_chaoss_contributors_vuoti():
    fake = FakeClient(rispondi=_rispondi_chaoss([], [CH1]))
    vista = github_api.chaoss(fake, FULL, [])
    assert vista.bus_factor.n == 0 and vista.bus_factor.top_login is None
    assert vista.totali == 1 and vista.closure_ratio == 100.0


def test_chaoss_500_senza_crash():
    fake = FakeClient(rispondi=_rispondi_fisso(core.Esito(500, {"message": "errore"})))
    vista = github_api.chaoss(fake, FULL, ["2026-08-01T00:00:00Z", "2026-08-02T00:00:00Z"])
    assert vista.esito.status == 500
    assert vista.esito_issue.status == 500
    assert vista.bus_factor.n == 0 and vista.frequenza.n == 2
    assert vista.totali == 0 and vista.closure_ratio is None
    assert vista.prima_num is None and vista.tempo_mediano_sec is None


# ---------------------------------------------------------------- trasversale D/E/J

def test_nuove_viste_senza_token():
    risposte = {
        "/actions/workflows/1/runs": core.Esito(200, {"workflow_runs": [RUN_1]}),
        "/actions/workflows": core.Esito(200, WFS_JSON),
        "/actions/jobs/1/logs": core.Esito(200, "log di prova"),
        "/notifications": core.Esito(200, NOTIF_JSON),
        "/contributors": core.Esito(200, CONTRIB),
        "/issues": core.Esito(200, [CH1]),
    }
    fake = FakeClient(risposte)
    viste = []
    viste += github_api.workflow(fake, FULL)
    viste += github_api.run_recenti(fake, FULL, 1)
    viste += github_api.job_falliti(fake, FULL, 1)
    viste.append(github_api.log_job(fake, FULL, 1))
    viste.append(github_api.notifiche(fake, TOKEN_FINTO))
    viste.append(github_api.chaoss(fake, FULL, ["2026-08-01T00:00:00Z",
                                                "2026-08-02T00:00:00Z"]))
    for vista in viste:
        assert TOKEN_FINTO not in repr(vista)
