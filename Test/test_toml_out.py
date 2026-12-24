# -*- coding: utf-8 -*-
"""Test F3 (0.3.0): serializzatore TOML stdlib `toml_out.dumps`.

Round-trip con `tomllib`: stringhe con escape e unicode, liste, tabelle
inline dentro liste, date/datetime/time (stringa ISO), booleani, interi,
float, chiavi quotate, sottotabelle, dict vuoti; rifiuto dei tipi non
supportati. ZERO rete.
"""

import datetime
import os
import sys
import tomllib

import pytest

QUI = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(os.path.dirname(QUI), "Script")
if SCRIPT not in sys.path:
    sys.path.insert(0, SCRIPT)

from n47lens import toml_out  # noqa: E402


def _roundtrip(data):
    testo = toml_out.dumps(data)
    assert testo.endswith("\n")
    assert not testo.endswith("\n\n")
    return tomllib.loads(testo)


def test_roundtrip_tipi_base():
    data = {
        "intero": 42,
        "negativo": -7,
        "float": 1.5,
        "vero": True,
        "falso": False,
        "testo": "ciao",
        "vuoto": "",
        "lista": ["a", "b", 3, True],
        "lista_vuota": [],
    }
    assert _roundtrip(data) == data


def test_roundtrip_stringhe_escape_e_unicode():
    data = {
        "virgolette": 'dire "ciao"',
        "barra": "C:\\Users\\Utente",
        "righe": "prima\nseconda\tcon tab",
        "controllo": "bell\x01e\x7f",
        "accenti": "città è già così — ✓",
        "apice": "l'apice",
    }
    assert _roundtrip(data) == data
    testo = toml_out.dumps({"accenti": "città è già così — ✓"})
    assert "città è già così — ✓" in testo
    assert "\\u" not in testo


def test_roundtrip_tabelle_e_inline():
    data = {
        "report": {"title": "N47Lens", "language": "it", "output": "r.txt"},
        "zenodo": {
            "records": [
                {"id": "123456", "label": "release 1.0"},
                {"id": "999", "label": ""},
            ]
        },
        "pypi": {"packages": []},
        "mentions": {"terms": []},
        "vuota": {},
    }
    assert _roundtrip(data) == data
    testo = toml_out.dumps(data)
    assert "[report]" in testo
    assert "[zenodo]" in testo
    assert 'records = [{ id = "123456", label = "release 1.0" }, { id = "999", label = "" }]' in testo
    assert "[pypi]" in testo
    assert "packages = []" in testo
    assert "[vuota]" in testo


def test_roundtrip_sottotabelle_annidate():
    data = {"a": {"b": {"c": 1}, "x": "y"}}
    assert _roundtrip(data) == data
    testo = toml_out.dumps(data)
    assert "[a]" in testo
    assert "[a.b]" in testo


def test_chiavi_non_semplici_quotate():
    data = {"chiave strana": 1, "normale-1": 2, "con.punto": 3, "ünïcode": 4}
    assert _roundtrip(data) == data
    testo = toml_out.dumps(data)
    assert '"chiave strana" = 1' in testo
    assert '"con.punto" = 3' in testo


def test_date_e_datetime_diventano_stringhe_iso():
    data = {
        "data": datetime.date(2026, 12, 20),
        "istante": datetime.datetime(2026, 12, 20, 10, 30, 0),
        "ora": datetime.time(8, 15),
    }
    letto = _roundtrip(data)
    assert letto == {
        "data": "2026-12-20",
        "istante": "2026-12-20T10:30:00",
        "ora": "08:15:00",
    }


def test_float_speciali():
    letto = _roundtrip({"nan": float("nan"), "inf": float("inf"),
                        "ninf": float("-inf")})
    assert letto["nan"] != letto["nan"]
    assert letto["inf"] == float("inf")
    assert letto["ninf"] == float("-inf")


@pytest.mark.parametrize("valore", [{1, 2}, object(), None, b"bytes"])
def test_tipi_non_supportati_rifiutati(valore):
    with pytest.raises(TypeError):
        toml_out.dumps({"x": valore})


def test_radice_non_dict_rifiutata():
    with pytest.raises(TypeError):
        toml_out.dumps(["non", "dict"])


def test_chiave_non_stringa_rifiutata():
    with pytest.raises(TypeError):
        toml_out.dumps({1: "x"})
