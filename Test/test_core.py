# -*- coding: utf-8 -*-
"""Test unitari di n47lens.core: parse_env, build_url, Contatori, Esito,
ClientHttp.get (con FakeRequests/FakeUrlopen: NIENTE rete), api_msg, parse_dt.

Solo stdlib + unittest.mock; time.sleep e' sempre patchato.
Eseguibile con `python -m pytest Test\\test_core.py -q` o `python test_core.py`.
"""

import datetime
import io
import os
import sys
import tempfile
import urllib.error
import urllib.request
from unittest.mock import patch

import pytest

QUI = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(os.path.dirname(QUI), "Script")
if SCRIPT not in sys.path:
    sys.path.insert(0, SCRIPT)

from n47lens import config, core


class FakeRispostaRequests:
    """Risposta finta di requests.get: status_code, text, headers, json()/ValueError."""

    def __init__(self, status_code=200, payload=None, text="", headers=None, json_errore=False):
        self.status_code = status_code
        self._payload = payload
        self.text = text
        self.headers = headers if headers is not None else {}
        self._json_errore = json_errore

    def json(self):
        if self._json_errore:
            raise ValueError("JSON non valido")
        return self._payload


class FakeRequests:
    """Sostituto di requests.get: consuma una lista di risposte o eccezioni."""

    def __init__(self, risposte):
        self.risposte = list(risposte)
        self.chiamate = []

    def get(self, url, headers=None, timeout=None, allow_redirects=True):
        self.chiamate.append({"url": url, "headers": dict(headers or {}),
                              "timeout": timeout, "allow_redirects": allow_redirects})
        r = self.risposte.pop(0)
        if isinstance(r, Exception):
            raise r
        return r


class FakeResponse:
    """Risposta finta per il ramo urllib (context manager + read/status/headers)."""

    def __init__(self, body, status=200, headers=None):
        self._body = body.encode("utf-8")
        self.status = status
        self.headers = headers if headers is not None else {}

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class FakeUrlopen:
    """Sostituto di urllib.request.urlopen: lista di risposte o eccezioni."""

    def __init__(self, risposte):
        self.risposte = list(risposte)
        self.chiamate = []

    def __call__(self, req, timeout=None):
        self.chiamate.append({"req": req, "timeout": timeout})
        r = self.risposte.pop(0)
        if isinstance(r, Exception):
            raise r
        return r


def _http_error(code, corpo, headers=None):
    fp = io.BytesIO(corpo.encode("utf-8"))
    return urllib.error.HTTPError("http://esempio", code, "errore", headers or {}, fp)


def _client(contatori=None, **kw):
    kw.setdefault("sleep", 0)
    kw.setdefault("backoff", 0)
    return core.ClientHttp(contatori if contatori is not None else core.Contatori(), **kw)


def _con_requests(risposte, **kw_client):
    """(fake, patch multipla) per il ramo requests: va usata con `with`."""
    fake = FakeRequests(risposte)
    cont = core.Contatori()
    client = _client(cont, **kw_client)
    return fake, cont, client


# ---------------------------------------------------------------- parse_env

def test_parse_env_file_esistente():
    contenuto = (
        "# commento\n"
        "\n"
        "   \n"
        "GITHUB_TOKEN=abc123\n"
        "  SPACED  =  valore con spazi  \n"
        'QUOTED="valore tra doppi"\n'
        "SINGLE='valore singolo'\n"
        "export EXPORTED=si\n"
        "UGUALE=a=b=c\n"
        "SENZA_UGUALE\n"
        "=valore_senza_chiave\n"
    )
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "prova.env")
        with open(path, "w", encoding="utf-8") as f:
            f.write(contenuto)
        env, err = core.parse_env(path)
    assert err is None
    assert env["GITHUB_TOKEN"] == "abc123"
    assert env["SPACED"] == "valore con spazi"
    assert env["QUOTED"] == "valore tra doppi"
    assert env["SINGLE"] == "valore singolo"
    assert env["EXPORTED"] == "si"
    assert env["UGUALE"] == "a=b=c"
    assert "SENZA_UGUALE" not in env
    assert env[""] == "valore_senza_chiave"  # comportamento reale documentato: chiave vuota ammessa


def test_parse_env_file_mancante():
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "non_esiste.env")
        env, err = core.parse_env(path)
    assert env == {}
    assert isinstance(err, str)
    assert err.startswith("[ERRORE] Impossibile leggere .env:")


# ---------------------------------------------------------------- build_url

def test_build_url():
    assert core.build_url("http://x/api", None) == "http://x/api"
    assert core.build_url("http://x/api", {}) == "http://x/api"
    assert core.build_url("http://x/api", {"n": 1}) == "http://x/api?n=1"
    assert core.build_url("http://x/api", {"q": "a b"}) == "http://x/api?q=a+b"
    assert core.build_url("http://x/api?p=1", {"q": "a/b"}) == "http://x/api?p=1&q=a%2Fb"
    assert core.build_url("http://x/api", {"b": 2, "a": 1}) == "http://x/api?b=2&a=1"


# ---------------------------------------------------------------- Contatori

def test_contatori_conteggi():
    c = core.Contatori()
    assert c.chiamate == 0
    assert c.rate_remaining == "?" and c.rate_limit == "?"
    assert c.log_scaricati == 0
    c.nuova_chiamata()
    c.nuova_chiamata()
    assert c.chiamate == 2


def test_contatori_rate():
    c = core.Contatori()
    c.aggiorna_rate({"X-RateLimit-Remaining": "10", "X-RateLimit-Limit": "60"})
    assert c.rate_remaining == "10" and c.rate_limit == "60"
    c.aggiorna_rate({"x-ratelimit-remaining": "9"})
    assert c.rate_remaining == "9" and c.rate_limit == "60"
    c.aggiorna_rate({"X-RateLimit-Remaining": "", "X-RateLimit-Limit": None})
    assert c.rate_remaining == "9" and c.rate_limit == "60"
    c.aggiorna_rate({"altro": "x"})
    assert c.rate_remaining == "9" and c.rate_limit == "60"
    c.aggiorna_rate(None)
    c.aggiorna_rate(42)
    assert c.rate_remaining == "9" and c.rate_limit == "60"


def test_contatori_cap_log():
    c = core.Contatori()
    esiti = [c.preleva_log() for _ in range(config.MAX_LOG + 2)]
    assert esiti[:config.MAX_LOG] == [True] * config.MAX_LOG
    assert esiti[config.MAX_LOG:] == [False, False]
    assert c.log_scaricati == config.MAX_LOG


# ---------------------------------------------------------------- Esito / api_msg / parse_dt

def test_esito_ok():
    assert core.Esito(200).ok is True
    for st in (0, 201, 301, 403, 404, 429, 500, -1):
        assert core.Esito(st).ok is False


def test_esito_messaggio():
    assert core.Esito(404, {"message": "Not Found"}).messaggio == ": Not Found"
    assert core.Esito(200, None).messaggio == ""
    assert core.Esito(200, {"altro": 1}).messaggio == ""
    assert core.Esito(500, {"message": "boom"}).messaggio == ": boom"


def test_api_msg():
    assert core.api_msg({"message": "ciao"}) == ": ciao"
    assert core.api_msg({}) == ""
    assert core.api_msg("errore") == ""
    assert core.api_msg(None) == ""
    assert core.api_msg([1, 2]) == ""
    assert core.api_msg({"message": ""}) == ""


def test_api_msg_troncamento():
    out = core.api_msg({"message": "x" * 300})
    assert out == ": " + "x" * 160
    assert len(out) == 162
    assert core.api_msg({"message": "x" * 160}) == ": " + "x" * 160


def test_api_msg_payload_strani():
    assert core.api_msg({"message": 12345}) == ": 12345"
    assert core.api_msg({"message": ["lista"]}) == ": ['lista']"
    assert core.api_msg({"message": None}) == ""
    assert core.api_msg({"message": 0}) == ""


def test_parse_dt():
    dt = core.parse_dt("2026-09-16T10:00:00Z")
    assert dt is not None
    assert dt.tzinfo is not None and dt.utcoffset() == datetime.timedelta(0)
    assert (dt.year, dt.month, dt.day, dt.hour) == (2026, 9, 16, 10)
    dt2 = core.parse_dt("2026-09-16T10:00:00+02:00")
    assert dt2.utcoffset() == datetime.timedelta(hours=2)
    assert core.parse_dt("2026-09-16") is not None
    assert core.parse_dt(None) is None
    assert core.parse_dt("") is None
    assert core.parse_dt(0) is None
    assert core.parse_dt("non-una-data") is None
    assert core.parse_dt("2026-13-45") is None


# ---------------------------------------------------------------- ClientHttp.get (requests)

@pytest.mark.skipif(not core.HAVE_REQUESTS, reason="requests non installato")
def test_client_get_200():
    fake, cont, client = _con_requests(
        [FakeRispostaRequests(200, {"login": "Strugiss"},
                              headers={"X-RateLimit-Remaining": "42", "X-RateLimit-Limit": "60"})],
        timeout=5)
    with patch.object(core.requests, "get", fake.get), patch.object(core.time, "sleep"):
        esito = client.get("http://esempio/api/utente", params={"a": "b c"})
    assert esito.status == 200 and esito.ok is True
    assert esito.data == {"login": "Strugiss"}
    assert esito.headers == {"X-RateLimit-Remaining": "42", "X-RateLimit-Limit": "60"}
    assert cont.chiamate == 1
    assert cont.rate_remaining == "42" and cont.rate_limit == "60"
    assert len(fake.chiamate) == 1
    assert fake.chiamate[0]["url"] == "http://esempio/api/utente?a=b+c"
    assert fake.chiamate[0]["timeout"] == 5
    assert fake.chiamate[0]["allow_redirects"] is True


@pytest.mark.skipif(not core.HAVE_REQUESTS, reason="requests non installato")
def test_client_get_404():
    fake, cont, client = _con_requests([FakeRispostaRequests(404, {"message": "Not Found"})])
    with patch.object(core.requests, "get", fake.get), patch.object(core.time, "sleep"):
        esito = client.get("http://esempio/api/manca")
    assert esito.status == 404 and esito.ok is False
    assert esito.messaggio == ": Not Found"
    assert len(fake.chiamate) == 1
    assert cont.chiamate == 1


@pytest.mark.skipif(not core.HAVE_REQUESTS, reason="requests non installato")
def test_client_get_403():
    fake, cont, client = _con_requests([FakeRispostaRequests(403, {"message": "Forbidden"})])
    with patch.object(core.requests, "get", fake.get), patch.object(core.time, "sleep"):
        esito = client.get("http://esempio/api/privato", token="T" * 20)
    assert esito.status == 403 and esito.ok is False
    assert esito.messaggio == ": Forbidden"
    assert len(fake.chiamate) == 1


@pytest.mark.skipif(not core.HAVE_REQUESTS, reason="requests non installato")
def test_client_get_429_retry_ok():
    fake, cont, client = _con_requests(
        [FakeRispostaRequests(429, {"message": "rate limit"}),
         FakeRispostaRequests(200, {"ok": True})],
        backoff=7)
    with patch.object(core.requests, "get", fake.get), \
            patch.object(core.time, "sleep") as sleep_mock:
        esito = client.get("http://esempio/api")
    assert esito.status == 200 and esito.data == {"ok": True}
    assert len(fake.chiamate) == 2 and cont.chiamate == 2
    sleep_mock.assert_any_call(7)
    assert sleep_mock.call_count == 3


@pytest.mark.skipif(not core.HAVE_REQUESTS, reason="requests non installato")
def test_client_get_500_retry_ko():
    fake, cont, client = _con_requests(
        [FakeRispostaRequests(500, {"message": "boom-1"}),
         FakeRispostaRequests(500, {"message": "boom-2"})])
    with patch.object(core.requests, "get", fake.get), patch.object(core.time, "sleep") as sleep_mock:
        esito = client.get("http://esempio/api")
    assert esito.status == 500 and esito.ok is False
    assert esito.messaggio == ": boom-2"
    assert len(fake.chiamate) == 2 and cont.chiamate == 2
    assert sleep_mock.call_count == 3


@pytest.mark.skipif(not core.HAVE_REQUESTS, reason="requests non installato")
def test_client_retry_secondo_fallito_ritorna_primo():
    fake, cont, client = _con_requests(
        [FakeRispostaRequests(429, {"message": "rate"}),
         core.requests.exceptions.ConnectionError("rete giu")])
    with patch.object(core.requests, "get", fake.get), patch.object(core.time, "sleep"):
        esito = client.get("http://esempio/api")
    assert esito.status == 429
    assert esito.messaggio == ": rate"
    assert len(fake.chiamate) == 2 and cont.chiamate == 2


@pytest.mark.skipif(not core.HAVE_REQUESTS, reason="requests non installato")
def test_client_eccezione_requests():
    fake, cont, client = _con_requests([core.requests.exceptions.Timeout("scaduto")])
    with patch.object(core.requests, "get", fake.get), patch.object(core.time, "sleep") as sleep_mock:
        esito = client.get("http://esempio/api")
    assert esito.status == -1 and esito.ok is False
    assert esito.data == {"message": "scaduto"}
    assert esito.headers == {}
    assert len(fake.chiamate) == 1 and cont.chiamate == 1
    assert sleep_mock.call_count == 1


@pytest.mark.skipif(not core.HAVE_REQUESTS, reason="requests non installato")
def test_client_get_json_non_valido():
    fake, cont, client = _con_requests([FakeRispostaRequests(200, json_errore=True)])
    with patch.object(core.requests, "get", fake.get), patch.object(core.time, "sleep"):
        esito = client.get("http://esempio/api")
    assert esito.status == 200 and esito.ok is True
    assert esito.data is None


@pytest.mark.skipif(not core.HAVE_REQUESTS, reason="requests non installato")
def test_client_get_raw_text():
    fake, cont, client = _con_requests([FakeRispostaRequests(200, text="riga1\nriga2\n")])
    with patch.object(core.requests, "get", fake.get), patch.object(core.time, "sleep"):
        esito = client.get("http://esempio/log", raw_text=True)
    assert esito.status == 200
    assert esito.data == "riga1\nriga2\n"


@pytest.mark.skipif(not core.HAVE_REQUESTS, reason="requests non installato")
def test_client_header_github():
    fake, cont, client = _con_requests([FakeRispostaRequests(200, {})])
    with patch.object(core.requests, "get", fake.get), patch.object(core.time, "sleep"):
        client.get("http://esempio/a", token="T" * 20)
        client.get("http://esempio/b")
    h_con = fake.chiamate[0]["headers"]
    h_senza = fake.chiamate[1]["headers"]
    assert h_con["Authorization"] == "Bearer " + "T" * 20
    assert h_con["Accept"] == "application/vnd.github+json"
    assert h_con["X-GitHub-Api-Version"] == "2022-11-28"
    assert h_con["User-Agent"] == "N47Lens/1.0.0"
    assert "Authorization" not in h_senza
    assert h_senza["Accept"] == "application/vnd.github+json"


@pytest.mark.skipif(not core.HAVE_REQUESTS, reason="requests non installato")
def test_client_header_non_github():
    fake, cont, client = _con_requests([FakeRispostaRequests(200, {})])
    with patch.object(core.requests, "get", fake.get), patch.object(core.time, "sleep"):
        client.get("http://esempio/a", token="T" * 20, non_github=True)
    h = fake.chiamate[0]["headers"]
    assert h["Accept"] == "application/json"
    assert h["User-Agent"] == "N47Lens/1.0.0"
    assert "Authorization" not in h
    assert "X-GitHub-Api-Version" not in h


# ---------------------------------------------------------------- ClientHttp.get (fallback urllib)

def _con_urllib(risposte, **kw_client):
    fake = FakeUrlopen(risposte)
    cont = core.Contatori()
    client = _client(cont, **kw_client)
    return fake, cont, client


def test_fallback_urllib_ok():
    fake, cont, client = _con_urllib([FakeResponse('{"a": 1}', status=200)])
    with patch.object(core, "HAVE_REQUESTS", False), \
            patch.object(core, "urllib", urllib, create=True), \
            patch.object(urllib.request, "urlopen", fake), \
            patch.object(core.time, "sleep"):
        esito = client.get("http://esempio/api")
    assert esito.status == 200 and esito.ok is True
    assert esito.data == {"a": 1}
    assert cont.chiamate == 1
    assert len(fake.chiamate) == 1


def test_fallback_urllib_404():
    fake, cont, client = _con_urllib(
        [_http_error(404, '{"message": "Not Found"}',
                     headers={"X-RateLimit-Remaining": "3", "X-RateLimit-Limit": "60"})])
    with patch.object(core, "HAVE_REQUESTS", False), \
            patch.object(core, "urllib", urllib, create=True), \
            patch.object(urllib.request, "urlopen", fake), \
            patch.object(core.time, "sleep"):
        esito = client.get("http://esempio/api/manca")
    assert esito.status == 404 and esito.ok is False
    assert esito.messaggio == ": Not Found"
    assert cont.rate_remaining == "3"
    assert len(fake.chiamate) == 1


def test_fallback_urllib_500_retry():
    fake, cont, client = _con_urllib(
        [_http_error(500, '{"message": "boom-1"}'), _http_error(500, '{"message": "boom-2"}')],
        backoff=5)
    with patch.object(core, "HAVE_REQUESTS", False), \
            patch.object(core, "urllib", urllib, create=True), \
            patch.object(urllib.request, "urlopen", fake), \
            patch.object(core.time, "sleep") as sleep_mock:
        esito = client.get("http://esempio/api")
    assert esito.status == 500
    assert esito.messaggio == ": boom-2"
    assert len(fake.chiamate) == 2 and cont.chiamate == 2
    sleep_mock.assert_any_call(5)


def test_fallback_urllib_rete():
    fake, cont, client = _con_urllib([OSError("rete giu")])
    with patch.object(core, "HAVE_REQUESTS", False), \
            patch.object(core, "urllib", urllib, create=True), \
            patch.object(urllib.request, "urlopen", fake), \
            patch.object(core.time, "sleep"):
        esito = client.get("http://esempio/api")
    assert esito.status == -1 and esito.ok is False
    assert "rete giu" in esito.data["message"]
    assert esito.headers == {}
    assert len(fake.chiamate) == 1 and cont.chiamate == 1


def test_fallback_urllib_raw_text_e_json_non_valido():
    fake, cont, client = _con_urllib([FakeResponse("testo grezzo", status=200),
                                      FakeResponse("non json", status=200)])
    with patch.object(core, "HAVE_REQUESTS", False), \
            patch.object(core, "urllib", urllib, create=True), \
            patch.object(urllib.request, "urlopen", fake), \
            patch.object(core.time, "sleep"):
        esito = client.get("http://esempio/api", raw_text=True)
        esito2 = client.get("http://esempio/api")
    assert esito.data == "testo grezzo"
    assert esito2.status == 200 and esito2.data is None


def main():
    test = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    for t in test:
        t()
    print("PASS: %d/%d test core" % (len(test), len(test)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
