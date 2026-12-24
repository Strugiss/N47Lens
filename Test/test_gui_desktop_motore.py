# -*- coding: utf-8 -*-
"""Test F4 (0.3.0): motore della GUI desktop (thread + coda, zero Tk, zero rete).

Copre gli 11 eventi `fase` (A, B, C, D, E, G, H, I, J, K, F), l'evento
`fatto` con `RisultatoRun`, l'evento `errore`, un run alla volta e la
privacy del token (negli eventi non compare mai). ZERO rete: FakeClient.
"""

import os
import sys
import threading

QUI = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(os.path.dirname(QUI), "Script")
if SCRIPT not in sys.path:
    sys.path.insert(0, SCRIPT)

from n47lens import config, core  # noqa: E402
from n47lens.gui_desktop.modello import FormConfig  # noqa: E402
from n47lens.gui_desktop.motore import Motore  # noqa: E402

TOKEN_FINTO = "ghp_TESTONLY_motore_0123456789abcdef"
ORDINE_FASI = list("ABCDEGHIJKF")
GLOBALI = (
    "OWNER", "REPOS", "OWNERS", "GITHUB_GROUPS", "PYPI_PACKAGE", "PYPI_PACKAGES",
    "ZENODO_RECORDS", "OPENALEX_MAILTO", "ORCID", "CASI_SOTTOMISSIONE",
    "TERMINI_MENZIONI", "ARCHIVE_QUERIES", "REPORT_TITLE", "REPORT_LANGUAGE",
)


def _isola(monkeypatch):
    for nome in GLOBALI:
        monkeypatch.setattr(config, nome, getattr(config, nome))


class FakeClient:
    """Client in memoria: risponde 404 a tutto, senza attese e senza rete."""

    def __init__(self, blocco=None):
        self.contatori = core.Contatori()
        self.token = ""
        self.blocco = blocco
        self.chiamate = 0

    def get(self, url, token=None, params=None, raw_text=False,
            retry=True, non_github=False):
        if self.blocco is not None:
            self.blocco.wait(timeout=5)
        self.chiamate += 1
        return core.Esito(404, {"message": "not found"})


def _config_minima():
    return FormConfig(owner="mario", repos=["progetto"]).a_dict()


def _leggi_fino_a(motore, tipo, timeout=20):
    eventi = []
    while True:
        evento = motore.eventi.get(timeout=timeout)
        eventi.append(evento)
        if evento[0] == tipo:
            return eventi


def test_run_completo_undici_fasi_e_fatto(monkeypatch):
    _isola(monkeypatch)
    fake = FakeClient()
    motore = Motore(client=fake)
    assert motore.in_corso() is False
    assert motore.avvia(_config_minima(), {"GITHUB_TOKEN": TOKEN_FINTO}) is True
    eventi = _leggi_fino_a(motore, "fatto")
    fasi = [e for e in eventi if e[0] == "fase"]
    assert [e[1] for e in fasi] == ORDINE_FASI
    assert [e[2] for e in fasi] == list(range(1, 12))
    assert all(e[3] == 11 for e in fasi)
    assert eventi[-1][0] == "fatto"
    risultato = eventi[-1][1]
    assert "CHECK GITHUB" in risultato.testo
    assert risultato.html is not None
    assert fake.token == TOKEN_FINTO
    motore._thread.join(timeout=5)
    assert motore.in_corso() is False


def test_token_mai_negli_eventi(monkeypatch):
    _isola(monkeypatch)
    fake = FakeClient()
    motore = Motore(client=fake)
    motore.avvia(_config_minima(), {"GITHUB_TOKEN": TOKEN_FINTO})
    eventi = _leggi_fino_a(motore, "fatto")
    rappresentazione = repr(eventi)
    assert TOKEN_FINTO not in rappresentazione
    assert TOKEN_FINTO not in eventi[-1][1].testo
    assert TOKEN_FINTO not in (eventi[-1][1].html or "")


def test_errore_config_non_valida(monkeypatch):
    _isola(monkeypatch)
    motore = Motore(client=FakeClient())
    config_dict = _config_minima()
    config_dict["github"]["repos"] = "non-una-lista"
    assert motore.avvia(config_dict, {"GITHUB_TOKEN": TOKEN_FINTO}) is True
    evento = motore.eventi.get(timeout=20)
    assert evento[0] == "errore"
    assert evento[1].startswith("ConfigError: ")
    assert TOKEN_FINTO not in evento[1]
    motore._thread.join(timeout=5)
    assert motore.in_corso() is False


def test_un_solo_run_alla_volta(monkeypatch):
    _isola(monkeypatch)
    blocco = threading.Event()
    fake = FakeClient(blocco=blocco)
    motore = Motore(client=fake)
    assert motore.avvia(_config_minima(), {}) is True
    assert motore.in_corso() is True
    assert motore.avvia(_config_minima(), {}) is False
    blocco.set()
    eventi = _leggi_fino_a(motore, "fatto")
    assert eventi[-1][0] == "fatto"
    motore._thread.join(timeout=5)
    assert motore.in_corso() is False
    # dopo il primo run se ne puo' avviare un altro
    assert motore.avvia(_config_minima(), {}) is True
    assert _leggi_fino_a(motore, "fatto")[-1][0] == "fatto"
    motore._thread.join(timeout=5)
