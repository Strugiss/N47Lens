# -*- coding: utf-8 -*-
"""Test F6: sezione A con più owner e titoli dinamici. ZERO rete."""

import os
import sys
from types import SimpleNamespace

QUI = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(os.path.dirname(QUI), "Script")
if SCRIPT not in sys.path:
    sys.path.insert(0, SCRIPT)

from n47lens import report  # noqa: E402


class Buffer:
    def __init__(self):
        self.righe = []

    def p(self, s=""):
        self.righe.append(str(s))

    def testo(self):
        return "\n".join(self.righe)


def _repo(nome, owner):
    esito = SimpleNamespace(ok=False, status=404, messaggio="")
    ana = SimpleNamespace(esito=esito)
    return report.RepoTrafficoVista(
        nome, ana, None, None, None, None, None, owner=owner)


def _testo(repos):
    buf = Buffer()
    data = report.ReportData(repos=repos, sottomissioni=[], menzioni=[])
    report.sezione_a(buf, data, lingua="it")
    return buf.testo()


def test_titolo_dinamico_con_due_owner():
    testo = _testo([_repo("r1", "Alfa"), _repo("r2", "Beta")])
    assert "A) TRAFFICO REPO (2 progetti)" in testo


def test_raggruppamento_per_owner():
    testo = _testo([_repo("r1", "Alfa"), _repo("r2", "Beta")])
    assert "## Alfa ##" in testo
    assert "-- Alfa/r1 --" in testo
    assert "## Beta ##" in testo
    assert "-- Beta/r2 --" in testo


def test_un_solo_owner_resta_piatto():
    testo = _testo([_repo("r1", "Alfa")])
    assert "A) TRAFFICO REPO (1 progetti)" in testo
    assert "-- r1 --" in testo
    assert "## Alfa ##" not in testo


def test_sezione_h_multi_package():
    buf = Buffer()
    data = report.ReportData(
        repos=[], sottomissioni=[], menzioni=[],
        pypi=[report.PypiBlocco("alfa", None, None, None),
              report.PypiBlocco("beta", None, None, None)])
    report.sezione_h(buf, data, lingua="it")
    testo = buf.testo()
    assert "H) PYPI (2 pacchetti)" in testo
    assert "-- alfa --" in testo
    assert "-- beta --" in testo


def test_sezione_h_un_package_resta_piatto():
    buf = Buffer()
    data = report.ReportData(
        repos=[], sottomissioni=[], menzioni=[],
        pypi=[report.PypiBlocco("alfa", None, None, None)])
    report.sezione_h(buf, data, lingua="it")
    testo = buf.testo()
    assert "H) PYPI (pacchetto alfa)" in testo
    assert "-- alfa --" not in testo
