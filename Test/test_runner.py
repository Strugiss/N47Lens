# -*- coding: utf-8 -*-
"""Test F8: runner unico, in memoria, senza stampa e senza file. ZERO rete."""

import os
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(os.path.dirname(QUI), "Script")
if SCRIPT not in sys.path:
    sys.path.insert(0, SCRIPT)

from n47lens import config, core, runner  # noqa: E402


class FakeClient:
    """Client che risponde 404 a tutto: esercita i rami d'errore senza rete."""

    def __init__(self):
        self.contatori = core.Contatori()
        self.token = "x" * 40

    def get(self, url, token=None, params=None, raw_text=False,
            retry=True, non_github=False):
        return core.Esito(404, {"message": "not found"})


def test_esegui_in_memoria_senza_stampa(monkeypatch, capsys):
    monkeypatch.setattr(config, "RETRY_PYPI_SEC", 0)
    steps = []
    risultato = runner.esegui({}, FakeClient(), lingua="it", on_step=steps.append)
    assert "CHECK GITHUB" in risultato.testo
    assert risultato.html is not None
    assert capsys.readouterr().out == ""
    assert len(steps) == 11
    assert set(steps) == set("ABCDEFGHIJK")


def test_esegui_inglese(monkeypatch, capsys):
    monkeypatch.setattr(config, "RETRY_PYPI_SEC", 0)
    risultato = runner.esegui({}, FakeClient(), lingua="en")
    assert "GITHUB CHECK" in risultato.testo
    assert capsys.readouterr().out == ""


def test_esegui_report_path_nel_testo(monkeypatch, capsys):
    monkeypatch.setattr(config, "RETRY_PYPI_SEC", 0)
    risultato = runner.esegui({}, FakeClient(), lingua="it",
                              report_path="Report/prova.txt")
    assert "Copia del report salvata in: Report/prova.txt" in risultato.testo
    assert capsys.readouterr().out == ""
