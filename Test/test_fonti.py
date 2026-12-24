# -*- coding: utf-8 -*-
"""Test unitari delle viste-fonti di PublishMonitor (F2): Zenodo, PyPI, OpenAlex.

Coprono zenodo_api.record/raccogli, pypi_api.recenti/complessivo/metadati/_con_retry
e openalex_api.autore/lavoro_per_doi/raccogli. Tutto con FakeClient in memoria ed
Esito finti: ZERO rete, nessun token reale (solo il segnaposto TOKEN_FINTO); il
sonno del retry PyPI e' sostituito da un finto registratore (nessuna attesa vera).
Eseguibile con `python -m pytest Test\\test_fonti.py -q`.
"""

import os
import sys

import pytest

QUI = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(os.path.dirname(QUI), "Script")
if SCRIPT not in sys.path:
    sys.path.insert(0, SCRIPT)

from n47lens import config, core, ecosystems_api, openalex_api, pypi_api, zenodo_api

TOKEN_FINTO = "T" * 20


class FakeClient:
    """Client finto con la firma completa di core.ClientHttp.get: mappa per sottostringa.

    Le chiavi piu' lunghe hanno precedenza; senza corrispondenza risponde 404.
    Accetta e registra i parametri retry/non_github usati dalle viste-fonti.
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


@pytest.fixture
def sonno(monkeypatch):
    """Sostituisce pypi_api.time con un finto registratore dei secondi dormiti."""

    class FintoTime:
        def __init__(self):
            self.dormite = []

        def sleep(self, sec):
            self.dormite.append(sec)

    finto = FintoTime()
    monkeypatch.setattr(pypi_api, "time", finto)
    return finto


# ---------------------------------------------------------------- Zenodo: record

RECORD_JSON = {
    "metadata": {
        "title": "  Observation   of a Classical\nPrethermal DTC  ",
        "publication_date": "2026-08-14",
        "version": "v1.0",
    },
    "created": "2026-08-14T10:00:00.000000Z",
    "stats": {"views": 120, "unique_views": 45, "downloads": 30, "unique_downloads": 12},
}


def test_record_200_con_stats():
    fake = FakeClient({"/records/21938548": core.Esito(200, RECORD_JSON)})
    vista = zenodo_api.record(fake, "21938548")
    assert vista.esito.ok is True
    assert vista.titolo == "Observation of a Classical Prethermal DTC"
    assert vista.pubblicazione == "2026-08-14"
    assert vista.versione == "v1.0"
    assert vista.views == 120
    assert vista.uniche == 45
    assert vista.download == 30
    assert vista.unici == 12
    assert fake.chiamate[0]["url"] == config.ZENODO_API + "/21938548"
    assert fake.chiamate[0]["token"] is None
    assert fake.chiamate[0]["non_github"] is True


def test_record_404():
    fake = FakeClient({"/records/21938548": core.Esito(404, {"message": "Not Found"})})
    vista = zenodo_api.record(fake, "21938548")
    assert vista.esito.ok is False
    assert vista.esito.status == 404
    assert (vista.titolo, vista.pubblicazione, vista.versione) == (None, None, None)
    assert (vista.views, vista.uniche, vista.download, vista.unici) == (None, None, None, None)


def test_record_campi_mancanti():
    fake = FakeClient({"/records/1": core.Esito(200, {})})
    vista = zenodo_api.record(fake, "1")
    assert vista.esito.ok is True
    assert vista.titolo is None
    assert vista.pubblicazione is None
    assert vista.versione is None
    assert (vista.views, vista.uniche, vista.download, vista.unici) == (None, None, None, None)
    fake2 = FakeClient({"/records/2": core.Esito(200, {"metadata": None, "stats": None})})
    vista2 = zenodo_api.record(fake2, "2")
    assert vista2.titolo is None and vista2.download is None


def test_record_fallback_created():
    payload = {"metadata": {"title": "Senza data"},
               "created": "2026-08-14T10:00:00.000000Z"}
    fake = FakeClient({"/records/2": core.Esito(200, payload)})
    assert zenodo_api.record(fake, "2").pubblicazione == "2026-08-14"

    payload2 = {"metadata": {"title": "Con data", "publication_date": "2026-01-02"},
                "created": "2026-08-14T10:00:00Z"}
    fake2 = FakeClient({"/records/3": core.Esito(200, payload2)})
    assert zenodo_api.record(fake2, "3").pubblicazione == "2026-01-02"


def test_record_payload_non_dict():
    fake = FakeClient({"/records/4": core.Esito(200, ["lista", "inattesa"])})
    vista = zenodo_api.record(fake, "4")
    assert vista.titolo is None and vista.download is None


# ---------------------------------------------------------------- Zenodo: raccogli

def _rispondi_zenodo(esiti_per_rid):
    def rispondi(url, token, params):
        rid = url.rsplit("/", 1)[-1]
        return esiti_per_rid.get(rid, core.Esito(404, {"message": "Not Found"}))
    return rispondi


def test_raccogli_8_record_totali_misti():
    assert len(config.ZENODO_RECORDS) == 8
    esiti = {}
    for i, (rid, nome) in enumerate(config.ZENODO_RECORDS):
        if i == 1:
            esiti[rid] = core.Esito(200, {"metadata": {"title": nome}, "stats": {}})
        elif i == 2:
            esiti[rid] = core.Esito(404, {"message": "Not Found"})
        else:
            esiti[rid] = core.Esito(200, {
                "metadata": {"title": nome},
                "stats": {"views": 200 + i, "unique_views": 10 + i,
                          "downloads": 100 + i, "unique_downloads": 1 + i}})
    fake = FakeClient(rispondi=_rispondi_zenodo(esiti))
    report = zenodo_api.raccogli(fake)
    inclusi = [i for i in range(8) if i not in (1, 2)]
    assert len(report.viste) == 8
    assert report.tot_download == sum(100 + i for i in inclusi)
    assert report.tot_views == sum(200 + i for i in inclusi)
    assert report.tot_uniche == sum(10 + i for i in inclusi)
    assert len(fake.chiamate) == 8
    assert [c["url"].rsplit("/", 1)[-1] for c in fake.chiamate] == [r for r, _ in config.ZENODO_RECORDS]
    assert report.viste[1].download is None
    assert report.viste[2].esito.ok is False


# ---------------------------------------------------------------- PyPI

RECENT_JSON = {"data": {"last_day": 4, "last_week": 19, "last_month": 87}}
OVERALL_JSON = {"data": [{"date": "2026-08-01", "downloads": 10},
                         {"date": "2026-08-03", "downloads": 5},
                         {"date": "2026-08-02", "downloads": None}]}
META_JSON = {"info": {"version": "0.2.3", "requires_python": ">=3.9"},
             "urls": [{"upload_time_iso_8601": "2026-08-10T09:00:00.000000Z"}]}


def test_recenti_200(sonno):
    fake = FakeClient({"/recent": core.Esito(200, RECENT_JSON)})
    vista = pypi_api.recenti(fake)
    assert vista.esito.ok is True
    assert (vista.last_day, vista.last_week, vista.last_month) == (4, 19, 87)
    assert vista.retry_avvenuto is False
    assert len(fake.chiamate) == 1
    assert sonno.dormite == []
    assert fake.chiamate[0]["url"] == (config.PYPISTATS_API + "/" + config.PYPI_PACKAGE
                                       + "/recent")
    assert fake.chiamate[0]["retry"] is False
    assert fake.chiamate[0]["non_github"] is True
    assert fake.chiamate[0]["token"] is None


def test_recenti_429_retry_429(sonno):
    fake = FakeClient({"/recent": [core.Esito(429, {"message": "rate limit"}),
                                   core.Esito(429, {"message": "rate limit"})]})
    vista = pypi_api.recenti(fake)
    assert vista.esito.status == 429
    assert vista.retry_avvenuto is True
    assert (vista.last_day, vista.last_week, vista.last_month) == (None, None, None)
    assert len(fake.chiamate) == 2
    assert sonno.dormite == [config.RETRY_PYPI_SEC]


def test_complessivo_200(sonno):
    fake = FakeClient({"/overall": core.Esito(200, OVERALL_JSON)})
    vista = pypi_api.complessivo(fake)
    assert vista.esito.ok is True
    assert vista.totale == 15
    assert vista.date_min == "2026-08-01"
    assert vista.date_max == "2026-08-03"
    assert vista.retry_avvenuto is False
    assert sonno.dormite == []
    assert fake.chiamate[0]["url"] == (config.PYPISTATS_API + "/" + config.PYPI_PACKAGE
                                       + "/overall?mirrors=false")


def test_complessivo_errore(sonno):
    fake = FakeClient({"/overall": [core.Esito(500, {"message": "errore"}),
                                    core.Esito(500, {"message": "errore"})]})
    vista = pypi_api.complessivo(fake)
    assert vista.esito.ok is False
    assert vista.totale == 0
    assert vista.date_min is None and vista.date_max is None
    assert vista.retry_avvenuto is True
    assert len(fake.chiamate) == 2
    assert sonno.dormite == [config.RETRY_PYPI_SEC]


def test_metadati_200():
    fake = FakeClient({"/json": core.Esito(200, META_JSON)})
    vista = pypi_api.metadati(fake)
    assert vista.esito.ok is True
    assert vista.versione == "0.2.3"
    assert vista.requires_python == ">=3.9"
    assert vista.upload == "2026-08-10T09:00:00.000000Z"
    assert fake.chiamate[0]["url"] == config.PYPI_API + "/" + config.PYPI_PACKAGE + "/json"
    assert fake.chiamate[0]["non_github"] is True
    assert fake.chiamate[0]["retry"] is True


def test_metadati_500():
    fake = FakeClient({"/json": core.Esito(500, {"message": "errore"})})
    vista = pypi_api.metadati(fake)
    assert vista.esito.ok is False
    assert (vista.versione, vista.requires_python, vista.upload) == (None, None, None)


def test_metadati_upload_fallback_e_urls_vuote():
    payload = {"info": {"version": "1.0"},
               "urls": [{"upload_time": "2026-07-01T00:00:00"}]}
    fake = FakeClient({"/json": core.Esito(200, payload)})
    vista = pypi_api.metadati(fake)
    assert vista.upload == "2026-07-01T00:00:00"
    assert vista.requires_python is None

    fake2 = FakeClient({"/json": core.Esito(200, {"info": {}, "urls": []})})
    assert pypi_api.metadati(fake2).upload is None


def test_con_retry_primo_200_nessun_retry(sonno):
    solo = core.Esito(200, {"ok": True})
    fake = FakeClient(rispondi=lambda url, token, params: solo)
    esito, retry = pypi_api._con_retry(fake, config.PYPISTATS_API + "/x/recent")
    assert esito is solo and retry is False
    assert len(fake.chiamate) == 1
    assert sonno.dormite == []
    assert fake.chiamate[0]["retry"] is False
    assert fake.chiamate[0]["non_github"] is True


def test_con_retry_primo_non200_secondo_200(sonno):
    url = config.PYPISTATS_API + "/" + config.PYPI_PACKAGE + "/recent"
    fake = FakeClient({url: [core.Esito(503, {"message": "giu"}),
                             core.Esito(200, {"data": {}})]})
    esito, retry = pypi_api._con_retry(fake, url)
    assert esito.ok is True and retry is True
    assert len(fake.chiamate) == 2
    assert sonno.dormite == [config.RETRY_PYPI_SEC]


def test_con_retry_primo_non200_secondo_non200(sonno):
    url = config.PYPISTATS_API + "/" + config.PYPI_PACKAGE + "/recent"
    fake = FakeClient({url: [core.Esito(500, {"message": "a"}),
                             core.Esito(429, {"message": "b"})]})
    esito, retry = pypi_api._con_retry(fake, url)
    assert esito.status == 429 and retry is True
    assert len(fake.chiamate) == 2
    assert sonno.dormite == [config.RETRY_PYPI_SEC]


# ---------------------------------------------------------------- OpenAlex

AUTORE_JSON = {"results": [{"display_name": "Alessandro Tulli",
                            "works_count": 14, "cited_by_count": 52}]}
LAVORO_JSON = {"title": "  Observation of a Classical\nPrethermal DTC ",
               "publication_year": 2026, "cited_by_count": 7}


def test_autore_200():
    fake = FakeClient({"/authors": core.Esito(200, AUTORE_JSON)})
    vista = openalex_api.autore(fake, config.ORCID)
    assert vista.esito.ok is True
    assert vista.trovato is True
    assert vista.nome == "Alessandro Tulli"
    assert vista.lavori == 14
    assert vista.citazioni == 52
    assert fake.chiamate[0]["url"] == config.OPENALEX_API + "/authors"
    assert fake.chiamate[0]["params"] == {"filter": "orcid:" + config.ORCID,
                                          "mailto": config.OPENALEX_MAILTO}
    assert fake.chiamate[0]["non_github"] is True
    assert fake.chiamate[0]["token"] is None


def test_autore_404_e_vuoto():
    fake = FakeClient({"/authors": core.Esito(404, {"message": "Not Found"})})
    vista = openalex_api.autore(fake, config.ORCID)
    assert vista.esito.ok is False and vista.trovato is False
    assert (vista.nome, vista.lavori, vista.citazioni) == (None, None, None)

    for payload in ({}, {"results": []}):
        fake2 = FakeClient({"/authors": core.Esito(200, payload)})
        vista2 = openalex_api.autore(fake2, config.ORCID)
        assert vista2.esito.ok is True and vista2.trovato is False
        assert vista2.nome is None


def test_lavoro_per_doi_200():
    doi = "10.5281/zenodo." + config.ZENODO_RECORDS[0][0]
    fake = FakeClient({"/works/": core.Esito(200, LAVORO_JSON)})
    vista = openalex_api.lavoro_per_doi(fake, doi)
    assert vista.esito.ok is True
    assert vista.trovato is True
    assert vista.doi == doi
    assert vista.titolo == "Observation of a Classical Prethermal DTC"
    assert vista.anno == 2026
    assert vista.citazioni == 7
    assert fake.chiamate[0]["url"] == config.OPENALEX_API + "/works/https://doi.org/" + doi
    assert fake.chiamate[0]["params"] == {"mailto": config.OPENALEX_MAILTO}


def test_lavoro_per_doi_404_none():
    fake = FakeClient({"/works/": core.Esito(404, {"message": "Not Found"})})
    assert openalex_api.lavoro_per_doi(fake, "10.5281/zenodo.1") is None
    assert len(fake.chiamate) == 1


def test_lavoro_per_doi_500():
    fake = FakeClient({"/works/": core.Esito(500, {"message": "errore"})})
    vista = openalex_api.lavoro_per_doi(fake, "10.5281/zenodo.1")
    assert vista is not None
    assert vista.esito.status == 500
    assert vista.trovato is False
    assert vista.doi == "10.5281/zenodo.1"
    assert (vista.titolo, vista.anno, vista.citazioni) == (None, None, None)


def _rispondi_openalex(esiti_per_rid):
    def rispondi(url, token, params):
        if url == config.OPENALEX_API + "/authors":
            return core.Esito(200, AUTORE_JSON)
        doi = url.rsplit("/works/https://doi.org/", 1)[1]
        rid = doi.rsplit("zenodo.", 1)[-1]
        return esiti_per_rid.get(rid, core.Esito(404, {"message": "Not Found"}))
    return rispondi


def test_raccogli_misto_trovati_e_citazioni():
    r = config.ZENODO_RECORDS
    esiti = {
        r[0][0]: core.Esito(200, LAVORO_JSON),
        r[1][0]: core.Esito(404, {"message": "Not Found"}),
        r[2][0]: core.Esito(500, {"message": "errore"}),
        r[3][0]: core.Esito(200, {"title": "Senza citazioni"}),
        r[4][0]: core.Esito(404, {"message": "Not Found"}),
        r[5][0]: core.Esito(200, {"title": "Terzo", "cited_by_count": 3}),
    }
    fake = FakeClient(rispondi=_rispondi_openalex(esiti))
    vista = openalex_api.raccogli(fake)
    assert vista.autore.trovato is True
    assert len(vista.voci) == 8
    assert [v[0] for v in vista.voci] == ["10.5281/zenodo." + rid for rid, _ in r]
    assert [v[1] for v in vista.voci] == [nome for _, nome in r]
    assert vista.voci[1][2] is None
    assert vista.voci[2][2].trovato is False
    assert vista.voci[2][2].esito.status == 500
    assert vista.trovati == 3
    assert vista.citazioni_totali == 10
    assert len(fake.chiamate) == 9


def test_raccogli_nessun_trovato():
    fake = FakeClient(rispondi=_rispondi_openalex({}))
    vista = openalex_api.raccogli(fake)
    assert vista.trovati == 0
    assert vista.citazioni_totali == 0
    assert all(v[2] is None for v in vista.voci)


# ---------------------------------------------------------------- fonti facoltative

def test_openalex_raccogli_orcid_vuoto_salta_autore(monkeypatch):
    monkeypatch.setattr(config, "ORCID", "")
    fake = FakeClient(rispondi=lambda url, token, params:
                      core.Esito(404, {"message": "Not Found"}))
    vista = openalex_api.raccogli(fake)
    assert vista.autore is None
    assert all("/authors" not in c["url"] for c in fake.chiamate)
    assert len(fake.chiamate) == len(config.ZENODO_RECORDS)
    assert vista.trovati == 0


def test_ecosystems_raccogli_senza_pacchetto():
    fake = FakeClient({"/repositories/": core.Esito(404, {"message": "Not Found"})})
    report = ecosystems_api.raccogli(fake, ["Acme/alpha"], "pypi.org", "")
    assert report.pacchetto is None
    assert len(report.repos) == 1
    assert all("/packages/" not in c["url"] for c in fake.chiamate)
    assert len(fake.chiamate) == 1
