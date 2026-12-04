# -*- coding: utf-8 -*-
"""Test unitari delle viste-mentioni esterne di PublishMonitor (F3): HN, Ecosyste.ms, Archive.

Coprono n47lens.hn_api (cerca/termini/raccogli), n47lens.ecosystems_api
(repo/pacchetto/raccogli) e n47lens.archive_api (cerca/raccogli). Tutto con
FakeClient in memoria ed Esito finti: ZERO rete, nessun token reale (solo il
segnaposto TOKEN_FINTO). Eseguibile con `python -m pytest Test\\test_menzioni_esterne.py -q`.
"""

import os
import sys

import pytest

QUI = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(os.path.dirname(QUI), "Script")
if SCRIPT not in sys.path:
    sys.path.insert(0, SCRIPT)

from n47lens import archive_api, config, core, ecosystems_api, hn_api

TOKEN_FINTO = "T" * 20


class FakeClient:
    """Client finto con la firma completa di core.ClientHttp.get: mappa per sottostringa.

    Le chiavi piu' lunghe hanno precedenza; senza corrispondenza risponde 404.
    Accetta e registra i parametri retry/non_github usati dalle viste esterne.
    """

    def __init__(self, risposte=None, rispondi=None, token=TOKEN_FINTO):
        self.token = token
        self.rispondi = rispondi
        self.risposte = dict(risposte or {})
        self.chiamate = []

    def get(self, url, token=None, params=None, raw_text=False, retry=True, non_github=False):
        self.chiamate.append({"url": url, "token": token, "params": params,
                              "raw_text": raw_text, "retry": retry,
                              "non_github": non_github})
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


def _hit(object_id, titolo, url="https://example.com", punti=5, commenti=1, autore="utente"):
    return {"objectID": object_id, "title": titolo, "url": url,
            "created_at": "2026-09-01T00:00:00Z", "points": punti,
            "num_comments": commenti, "author": autore}


# ---------------------------------------------------------------- Hacker News: cerca

HIT_HN = {
    "objectID": "41001",
    "title": "Show HN: N47Lab research timeline",
    "url": "https://github.com/Strugiss/research-timeline",
    "created_at": "2026-08-01T09:00:00Z",
    "points": 42,
    "num_comments": 7,
    "author": "n47fan",
}


def test_hn_cerca_200_hit_realistiche():
    fake = FakeClient({"/search": core.Esito(200, {"nbHits": 2, "hits": [
        HIT_HN,
        _hit("41002", "Tool senza il nome nel titolo",
             url="https://github.com/Strugiss/N47Lab", punti=3, commenti=0, autore="altro"),
    ]})})
    vista = hn_api.cerca(fake, "N47Lab")
    assert vista.esito.ok is True
    assert vista.etichetta == "N47Lab"
    assert vista.nb_hits == 2
    assert vista.rilevanti == 2
    assert vista.scartati == 0
    assert len(vista.voci) == 2
    voce = vista.voci[0]
    assert voce.objectID == "41001"
    assert voce.titolo == "Show HN: N47Lab research timeline"
    assert voce.url == "https://github.com/Strugiss/research-timeline"
    assert voce.created_at == "2026-08-01T09:00:00Z"
    assert voce.punti == 42
    assert voce.commenti == 7
    assert voce.autore == "n47fan"
    assert fake.chiamate[0]["url"] == config.HN_API + "/search"
    assert fake.chiamate[0]["params"] == [("query", "N47Lab"), ("tags", "story"),
                                          ("hitsPerPage", config.HN_HITS)]
    assert fake.chiamate[0]["non_github"] is True
    assert fake.chiamate[0]["token"] is None


def test_hn_cerca_filtro_precisione_scarta_falso_positivo():
    falso = _hit("41003", "Progetto omonimo di altro autore",
                 url="https://example.com/altro-progetto")
    fake = FakeClient({"/search": core.Esito(200, {"nbHits": 75, "hits": [falso]})})
    vista = hn_api.cerca(fake, "N47Lab")
    assert vista.esito.ok is True
    assert vista.nb_hits == 75
    assert vista.rilevanti == 0
    assert vista.scartati == 1
    assert vista.voci == []


def test_hn_cerca_vuoto():
    fake = FakeClient({"/search": core.Esito(200, {"nbHits": 0, "hits": []})})
    vista = hn_api.cerca(fake, "N47Lab")
    assert vista.esito.ok is True
    assert vista.nb_hits == 0
    assert vista.rilevanti == 0 and vista.scartati == 0
    assert vista.voci == []


@pytest.mark.parametrize("status", [429, 500])
def test_hn_cerca_status_non_ok(status):
    fake = FakeClient({"/search": core.Esito(status, {"message": "errore"})})
    vista = hn_api.cerca(fake, "N47Lab")
    assert vista.esito.ok is False
    assert vista.esito.status == status
    assert vista.nb_hits is None
    assert vista.rilevanti == 0 and vista.scartati == 0
    assert vista.voci == []


def test_hn_cerca_hits_non_lista_nb_hits_none():
    fake = FakeClient({"/search": core.Esito(200, {"nbHits": 5, "hits": {"0": HIT_HN}})})
    vista = hn_api.cerca(fake, "N47Lab")
    assert vista.esito.ok is True
    assert vista.nb_hits is None
    assert vista.voci == []
    fake2 = FakeClient({"/search": core.Esito(200, ["lista", "inattesa"])})
    vista2 = hn_api.cerca(fake2, "N47Lab")
    assert vista2.nb_hits is None
    assert vista2.voci == []


def test_hn_cerca_nbhits_non_int_e_hit_non_dict():
    fake = FakeClient({"/search": core.Esito(200, {
        "nbHits": "3",
        "hits": ["stringa", 42, _hit("41004", "N47Lab tra i non dict")],
    })})
    vista = hn_api.cerca(fake, "N47Lab")
    assert vista.nb_hits == 0
    assert vista.rilevanti == 1
    assert vista.scartati == 0
    assert len(vista.voci) == 1
    assert vista.voci[0].objectID == "41004"


def test_hn_cerca_top_n():
    hits = [_hit("id-%d" % i, "N47Lab numero %d" % i) for i in range(5)]
    fake = FakeClient({"/search": core.Esito(200, {"nbHits": 5, "hits": hits})})
    vista = hn_api.cerca(fake, "N47Lab")
    assert vista.rilevanti == 5
    assert len(vista.voci) == config.HN_TOP == 3
    assert [v.objectID for v in vista.voci] == ["id-0", "id-1", "id-2"]


def test_hn_cerca_fallback_story_title_story_url():
    hit_a = {"objectID": "9", "title": "", "story_title": "N47Lab A",
             "story_url": "https://example.com/a", "created_at": "2026-09-01T00:00:00Z",
             "points": 2, "num_comments": 0, "author": "u"}
    hit_b = {"objectID": "10", "title": "N47Lab B", "story_title": "ignorato",
             "url": None, "story_url": "https://github.com/Strugiss/N47Lab-B",
             "created_at": "2026-09-02T00:00:00Z", "points": 1, "num_comments": 3,
             "author": "v"}
    fake = FakeClient({"/search": core.Esito(200, {"nbHits": 2, "hits": [hit_a, hit_b]})})
    vista = hn_api.cerca(fake, "N47Lab")
    assert vista.rilevanti == 2 and vista.scartati == 0
    assert vista.voci[0].titolo == "N47Lab A"
    assert vista.voci[0].url == "https://example.com/a"
    assert vista.voci[1].titolo == "N47Lab B"
    assert vista.voci[1].url == "https://github.com/Strugiss/N47Lab-B"


# ---------------------------------------------------------------- Hacker News: termini

def test_hn_termini_ordine_ed_etichette():
    elenco = ["N47Lab", "TRILogos"]

    def rispondi(url, token, params):
        q = dict(params)["query"]
        return core.Esito(200, {"nbHits": 1, "hits": [
            _hit("id-" + q, "Post su " + q)]})

    fake = FakeClient(rispondi=rispondi)
    viste = hn_api.termini(fake, elenco)
    assert [v.etichetta for v in viste] == elenco
    assert all(v.esito.ok and len(v.voci) == 1 for v in viste)
    assert [dict(c["params"])["query"] for c in fake.chiamate] == elenco


# ---------------------------------------------------------------- Hacker News: raccogli

def test_hn_raccogli_dedup_objectid_e_ricerca_url():
    def rispondi(url, token, params):
        q = dict(params)["query"]
        if q == "N47Lab":
            return core.Esito(200, {"nbHits": 2, "hits": [
                _hit("1", "N47Lab primo"), _hit("2", "N47Lab secondo")]})
        if q == "Strugiss":
            return core.Esito(200, {"nbHits": 2, "hits": [
                _hit("2", "Strugiss cita N47Lab"), _hit("3", "Strugiss ancora")]})
        if q == "github.com/Strugiss":
            return core.Esito(200, {"nbHits": 2, "hits": [
                _hit("3", "terzo", url="https://github.com/Strugiss/N47Lab"),
                _hit("4", "quarto", url="https://github.com/Strugiss/research-timeline")]})
        return core.Esito(404, {"message": "query inattesa"})

    fake = FakeClient(rispondi=rispondi)
    report = hn_api.raccogli(fake, ["N47Lab", "Strugiss"], "Strugiss")
    assert [v.etichetta for v in report.viste] == ["N47Lab", "Strugiss"]
    assert report.url_vista is not None
    assert report.url_vista.etichetta == "github.com/Strugiss"
    assert report.rilevanti_totali == 6
    assert report.dedup_totali == 4
    assert len(fake.chiamate) == 3
    assert fake.chiamate[-1]["params"] == [
        ("query", "github.com/Strugiss"), ("tags", "story"),
        ("hitsPerPage", config.HN_HITS), ("restrictSearchableAttributes", "url")]
    assert fake.chiamate[-1]["url"] == config.HN_API + "/search"
    assert all(c["non_github"] is True for c in fake.chiamate)


# ---------------------------------------------------------------- Ecosyste.ms: repo

REPO_ECO = {
    "full_name": "Strugiss/N47Lab",
    "stargazers_count": 7,
    "forks_count": 2,
    "open_issues_count": 4,
    "license": {"spdx_id": "MIT", "name": "MIT License"},
    "language": "Python",
    "pushed_at": "2026-09-16T08:00:00Z",
    "last_synced_at": "2026-09-17T02:00:00Z",
}


def test_eco_repo_200():
    fake = FakeClient({"/repositories/": core.Esito(200, REPO_ECO)})
    vista = ecosystems_api.repo(fake, "Strugiss/N47Lab")
    assert vista.esito.ok is True
    assert vista.full_name == "Strugiss/N47Lab"
    assert vista.stelle == 7
    assert vista.fork == 2
    assert vista.issue_aperte == 4
    assert vista.licenza == "MIT"
    assert vista.linguaggio == "Python"
    assert vista.push == "2026-09-16T08:00:00Z"
    assert vista.sincronizzato == "2026-09-17T02:00:00Z"
    assert fake.chiamate[0]["url"] == (config.ECOSYSTEMS_REPOS_API +
                                       "/hosts/GitHub/repositories/Strugiss%2FN47Lab")
    assert fake.chiamate[0]["non_github"] is True
    assert fake.chiamate[0]["token"] is None


def test_eco_repo_404_e_payload_non_dict():
    fake = FakeClient({"/repositories/": core.Esito(404, {"message": "Not Found"})})
    vista = ecosystems_api.repo(fake, "Strugiss/N47Lab")
    assert vista.esito.ok is False
    assert (vista.full_name, vista.stelle, vista.fork, vista.issue_aperte) == (None, None, None, None)
    assert (vista.licenza, vista.linguaggio, vista.push, vista.sincronizzato) == (None, None, None, None)
    fake2 = FakeClient({"/repositories/": core.Esito(200, ["lista", "inattesa"])})
    vista2 = ecosystems_api.repo(fake2, "Strugiss/N47Lab")
    assert vista2.esito.ok is True
    assert vista2.stelle is None and vista2.licenza is None


@pytest.mark.parametrize("valore,atteso", [
    ({"spdx_id": "MIT", "name": "MIT License"}, "MIT"),
    ({"spdx_id": None, "name": "Apache-2.0"}, "Apache-2.0"),
    ({"key": "mit"}, "mit"),
    ("MIT", "MIT"),
    ("", None),
    (None, None),
    ({}, None),
    (123, None),
])
def test_eco_repo_licenza_valori_possibili(valore, atteso):
    fake = FakeClient({"/repositories/": core.Esito(200, dict(REPO_ECO, license=valore))})
    vista = ecosystems_api.repo(fake, "Strugiss/N47Lab")
    assert vista.licenza == atteso


# ---------------------------------------------------------------- Ecosyste.ms: pacchetto

PACCHETTO_ECO = {
    "name": "research-timeline",
    "versions_count": 5,
    "latest_release_number": "0.2.3",
    "latest_release_published_at": "2026-08-10T09:00:00Z",
    "first_release_published_at": "2026-05-01T00:00:00Z",
    "dependent_packages_count": 0,
    "dependent_repos_count": 3,
    "downloads": 1234,
    "downloads_period": "last-month",
    "maintainers": [{"login": "Strugiss"}],
}


def test_eco_pacchetto_200():
    fake = FakeClient({"/packages/": core.Esito(200, PACCHETTO_ECO)})
    vista = ecosystems_api.pacchetto(fake, config.ECOSYSTEMS_REGISTRY, config.PYPI_PACKAGE)
    assert vista.esito.ok is True
    assert vista.nome == "research-timeline"
    assert vista.versioni == 5
    assert vista.ultima_versione == "0.2.3"
    assert vista.ultima_data == "2026-08-10T09:00:00Z"
    assert vista.prima_data == "2026-05-01T00:00:00Z"
    assert vista.dipendenti_pacchetti == 0
    assert vista.dipendenti_repo == 3
    assert vista.download == 1234
    assert vista.periodo_download == "last-month"
    assert vista.manutentori == ["Strugiss"]
    assert fake.chiamate[0]["url"] == (config.ECOSYSTEMS_PACKAGES_API + "/registries/"
                                       + config.ECOSYSTEMS_REGISTRY + "/packages/"
                                       + config.PYPI_PACKAGE)
    assert fake.chiamate[0]["non_github"] is True
    assert fake.chiamate[0]["token"] is None


def test_eco_pacchetto_404_e_nome_fallback():
    fake = FakeClient({"/packages/": core.Esito(404, {"message": "Not Found"})})
    vista = ecosystems_api.pacchetto(fake, config.ECOSYSTEMS_REGISTRY, config.PYPI_PACKAGE)
    assert vista.esito.ok is False
    assert (vista.nome, vista.versioni, vista.ultima_versione) == (None, None, None)
    assert vista.manutentori == []
    senza_nome = {k: v for k, v in PACCHETTO_ECO.items() if k != "name"}
    fake2 = FakeClient({"/packages/": core.Esito(200, senza_nome)})
    vista2 = ecosystems_api.pacchetto(fake2, config.ECOSYSTEMS_REGISTRY, config.PYPI_PACKAGE)
    assert vista2.nome == config.PYPI_PACKAGE
    fake3 = FakeClient({"/packages/": core.Esito(200, dict(PACCHETTO_ECO, name=""))})
    assert ecosystems_api.pacchetto(
        fake3, config.ECOSYSTEMS_REGISTRY, config.PYPI_PACKAGE).nome == config.PYPI_PACKAGE


def test_eco_pacchetto_manutentori_dict_stringhe_e_voci_vuote():
    payload = dict(PACCHETTO_ECO, maintainers=[
        {"login": "Strugiss"},
        {"name": "Alessandro"},
        {"email": "a@example.com"},
        {"login": "", "name": "Fallback Nome"},
        "stringa-diretta",
        "",
        None,
        123,
        {},
    ])
    fake = FakeClient({"/packages/": core.Esito(200, payload)})
    vista = ecosystems_api.pacchetto(fake, config.ECOSYSTEMS_REGISTRY, config.PYPI_PACKAGE)
    assert vista.manutentori == ["Strugiss", "Alessandro", "a@example.com",
                                 "Fallback Nome", "stringa-diretta"]


@pytest.mark.parametrize("valore", [None, {}, "stringa-diretta", 7])
def test_eco_pacchetto_manutentori_non_lista(valore):
    fake = FakeClient({"/packages/": core.Esito(200, dict(PACCHETTO_ECO, maintainers=valore))})
    vista = ecosystems_api.pacchetto(fake, config.ECOSYSTEMS_REGISTRY, config.PYPI_PACKAGE)
    assert vista.manutentori == []


# ---------------------------------------------------------------- Ecosyste.ms: raccogli

def test_eco_raccogli_ordine_config_repos():
    fulls = [config.repo_full(r) for r in config.REPOS]

    def rispondi(url, token, params):
        if "/repositories/" in url:
            return core.Esito(200, {"full_name": url.rsplit("/", 1)[-1].replace("%2F", "/")})
        return core.Esito(200, {"name": config.PYPI_PACKAGE})

    fake = FakeClient(rispondi=rispondi)
    report = ecosystems_api.raccogli(fake, fulls, config.ECOSYSTEMS_REGISTRY, config.PYPI_PACKAGE)
    assert [r for r, _ in report.repos] == fulls
    assert [v.full_name for _, v in report.repos] == fulls
    assert len(report.repos) == len(config.REPOS)
    assert report.pacchetto is not None and report.pacchetto.nome == config.PYPI_PACKAGE
    assert len(fake.chiamate) == len(fulls) + 1
    assert [c["url"].rsplit("/", 1)[-1].replace("%2F", "/")
            for c in fake.chiamate[:-1]] == fulls
    assert "/packages/" in fake.chiamate[-1]["url"]


def test_eco_raccogli_errori_senza_crash():
    def rispondi(url, token, params):
        if "/repositories/" in url:
            return core.Esito(500, {"message": "errore"})
        return core.Esito(404, {"message": "Not Found"})

    fake = FakeClient(rispondi=rispondi)
    report = ecosystems_api.raccogli(fake, ["Strugiss/N47Lab"], config.ECOSYSTEMS_REGISTRY,
                                     config.PYPI_PACKAGE)
    assert report.repos[0][1].esito.status == 500
    assert report.repos[0][1].stelle is None
    assert report.pacchetto.esito.status == 404
    assert report.pacchetto.manutentori == []


# ---------------------------------------------------------------- Internet Archive: cerca

ARCHIVE_JSON = {"response": {"numFound": 12, "start": 0, "docs": [
    {"identifier": "zenodo-1", "title": ["N47Lab PRL preprint"],
     "date": "2026-08-14T00:00:00Z"},
    {"identifier": "zenodo-2", "title": "research-timeline v0.2.3",
     "date": ["2026-08-10", "2026-01-01"]},
    {"identifier": "zenodo-3", "title": None, "date": []},
    {"identifier": "zenodo-4", "title": "quarto", "date": "2026-08-01"},
    {"identifier": "zenodo-5", "title": "quinto", "date": "2026-08-02"},
]}}


def test_archive_cerca_200_params_tuple_e_top():
    fake = FakeClient({config.ARCHIVE_API: core.Esito(200, ARCHIVE_JSON)})
    etichetta, query = config.ARCHIVE_QUERIES[0]
    vista = archive_api.cerca(fake, etichetta, query)
    assert vista.esito.ok is True
    assert vista.etichetta == etichetta and vista.query == query
    assert vista.num_found == 12
    assert len(vista.items) == config.ARCHIVE_TOP == 3
    assert vista.items[0].identifier == "zenodo-1"
    assert vista.items[0].titolo == "N47Lab PRL preprint"
    assert vista.items[0].data == "2026-08-14T00:00:00Z"
    assert vista.items[1].titolo == "research-timeline v0.2.3"
    assert vista.items[1].data == "2026-08-10"
    assert vista.items[2].titolo is None and vista.items[2].data is None
    assert fake.chiamate[0]["url"] == config.ARCHIVE_API
    assert fake.chiamate[0]["params"] == [
        ("q", query),
        ("fl[]", "identifier"),
        ("fl[]", "title"),
        ("fl[]", "date"),
        ("rows", config.ARCHIVE_ROWS),
        ("page", 1),
        ("output", "json"),
    ]
    assert fake.chiamate[0]["non_github"] is True
    assert fake.chiamate[0]["token"] is None


def test_archive_cerca_vuoto():
    fake = FakeClient({config.ARCHIVE_API: core.Esito(200, {
        "response": {"numFound": 0, "docs": []}})})
    vista = archive_api.cerca(fake, "Titolo PRL", '"qualcosa"')
    assert vista.esito.ok is True
    assert vista.num_found == 0
    assert vista.items == []


@pytest.mark.parametrize("payload,atteso_found,attesi_items", [
    ({}, None, []),
    ({"response": None}, None, []),
    ({"response": ["lista"]}, None, []),
    ({"error": "[BACKEND_ERROR] Invalid or no response from Elasticsearch"}, None, []),
    ({"response": {"numFound": 3}}, 3, []),
    ({"response": {"numFound": 3, "docs": None}}, 3, []),
    ({"response": {"numFound": "3", "docs": []}}, None, []),
    ({"response": {"docs": [{"identifier": "a"}]}}, 0, ["a"]),
])
def test_archive_cerca_strutture_inattese(payload, atteso_found, attesi_items):
    fake = FakeClient({config.ARCHIVE_API: core.Esito(200, payload)})
    vista = archive_api.cerca(fake, "e", "q")
    assert vista.esito.ok is True
    assert vista.num_found == atteso_found
    assert [i.identifier for i in vista.items] == attesi_items


def test_archive_cerca_error_senza_response_risposta_inattesa():
    """Backend IA: HTTP 200 con {"error": ...} e nessun "response": num_found None.

    Stesso pattern di hn_api (nb_hits=None): il renderer distingue "risposta
    inattesa" da un vero zero item.
    """
    payload = {"error": "[BACKEND_ERROR] Invalid or no response from Elasticsearch"}
    fake = FakeClient({config.ARCHIVE_API: core.Esito(200, payload)})
    vista = archive_api.cerca(fake, "DOI PRL", '"10.5281/zenodo.21938548"')
    assert vista.esito.ok is True
    assert vista.num_found is None
    assert vista.items == []


def test_archive_cerca_data_non_dict_e_doc_non_dict():
    fake = FakeClient({config.ARCHIVE_API: core.Esito(200, ["lista", "inattesa"])})
    vista = archive_api.cerca(fake, "e", "q")
    assert vista.num_found is None and vista.items == []
    payload = {"response": {"numFound": 5, "docs": [
        {"identifier": "a", "title": "A"},
        "spazzatura",
        {"identifier": "b", "title": "B"},
        None,
        {"identifier": "c", "title": "C"},
        {"identifier": "d", "title": "D"},
    ]}}
    fake2 = FakeClient({config.ARCHIVE_API: core.Esito(200, payload)})
    vista2 = archive_api.cerca(fake2, "e", "q")
    assert [i.identifier for i in vista2.items] == ["a", "b", "c"]
    assert vista2.num_found == 5


@pytest.mark.parametrize("status", [429, 500])
def test_archive_cerca_esito_non_ok(status):
    fake = FakeClient({config.ARCHIVE_API: core.Esito(status, {"message": "errore"})})
    vista = archive_api.cerca(fake, "e", "q")
    assert vista.esito.ok is False
    assert vista.esito.status == status
    assert vista.num_found is None and vista.items == []


# ---------------------------------------------------------------- Internet Archive: raccogli

def test_archive_raccogli_totali_e_ordine():
    def rispondi(url, token, params):
        q = dict(params)["q"]
        if q == "q1":
            return core.Esito(200, {"response": {"numFound": 5, "docs": [
                {"identifier": "a", "title": "A"},
                {"identifier": "b", "title": "B"}]}})
        return core.Esito(200, {"response": {"numFound": 0, "docs": []}})

    fake = FakeClient(rispondi=rispondi)
    report = archive_api.raccogli(fake, [("Uno", "q1"), ("Due", "q2")])
    assert [v.etichetta for v in report.viste] == ["Uno", "Due"]
    assert [v.query for v in report.viste] == ["q1", "q2"]
    assert report.tot_found == 5
    assert report.tot_items == 2
    assert len(fake.chiamate) == 2
    assert all(c["url"] == config.ARCHIVE_API for c in fake.chiamate)
    assert all(c["non_github"] is True for c in fake.chiamate)
    assert all(c["token"] is None for c in fake.chiamate)
