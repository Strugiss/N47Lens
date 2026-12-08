# -*- coding: utf-8 -*-
"""F0 — confronto golden 0.1.0 vs report 0.2.0 (testo e HTML).

I golden `Test/dati/golden_it_010.txt` e `.html` sono stati prodotti dal codice
0.1.0 con `Test/genera_golden.py` (mai scritti a mano). Qui si rigenera la
stessa ReportData con il codice corrente e si confronta dopo normalizzazione
di data, durata, versione, rate limit e numero di chiamate.

Atteso: il testo 0.2.0 differisce dal 0.1.0 per UNA sola riga, quella del
totale Zenodo (C3: 7 -> 8 record); l'HTML resta identico a meno dei tre
`<link>` a Google Fonts rimossi in F4 (nessuna richiesta esterna). ZERO rete.
"""

import datetime
import os
import re
import sys
from dataclasses import replace
from pathlib import Path

QUI = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(os.path.dirname(QUI), "Script")
for percorso in (SCRIPT, QUI):
    if percorso not in sys.path:
        sys.path.insert(0, percorso)

from genera_golden import GOLDEN_HTML, GOLDEN_TXT, Buffer, dati_golden  # noqa: E402
from n47lens import core, report, report_html  # noqa: E402

SOSTITUZIONI_HTML = [
    (re.compile(r"<title>N47Lens — Report del [^<]*</title>"),
     "<title>N47Lens — Report del [[DATA]]</title>"),
    (re.compile(r"<b>Esecuzione:</b> [^<]* \(locale\)"),
     "<b>Esecuzione:</b> [[DATA]] (locale)"),
    (re.compile(r"<b>Durata:</b> [^<]* &nbsp;"),
     "<b>Durata:</b> [[DURATA]] &nbsp;"),
    (re.compile(r"<b>Versione:</b> [^<]* &nbsp;"),
     "<b>Versione:</b> [[VERSIONE]] &nbsp;"),
    (re.compile(r"<b>Chiamate HTTP:</b> [^<]*</div>"),
     "<b>Chiamate HTTP:</b> [[CHIAMATE]]</div>"),
    (re.compile(r'<div class="val">[^<]*</div><div class="lab">rate limit GitHub</div>'),
     '<div class="val">[[RATE_LIMIT]]</div>'
     '<div class="lab">rate limit GitHub</div>'),
    (re.compile(r"Rate limit GitHub \(ultima chiamata\): [^·]*· "
                r"Chiamate HTTP totali: [^ ]* \(incluse le ripetizioni da retry\)"),
     "Rate limit GitHub (ultima chiamata): [[RATE_LIMIT]] · "
     "Chiamate HTTP totali: [[CHIAMATE]] (incluse le ripetizioni da retry)"),
    (re.compile(r"N47Lens [0-9][^<]*</div>"),
     "N47Lens [[VERSIONE]]</div>"),
]


def normalizza_testo(testo):
    """Neutralizza i campi variabili (data, rate limit, chiamate, percorso).

    Durata e versione non compaiono nel report testuale: la normalizzazione
    esiste per uniformita' con l'HTML e per il futuro.
    """
    righe = []
    for riga in testo.splitlines():
        if riga.startswith("Data esecuzione: "):
            riga = "Data esecuzione: [[DATA]] (locale)"
        elif riga.startswith("Rate limit GitHub (ultima chiamata): "):
            riga = "Rate limit GitHub (ultima chiamata): [[RATE_LIMIT]]"
        elif riga.startswith("Chiamate HTTP totali: "):
            riga = "Chiamate HTTP totali: [[CHIAMATE]]"
        elif riga.startswith("Copia del report salvata in: "):
            riga = "Copia del report salvata in: [[PERCORSO]]"
        righe.append(riga)
    return "\n".join(righe)


def normalizza_html(testo):
    """Neutralizza data, durata, versione, rate limit e chiamate nell'HTML."""
    for espressione, sostituto in SOSTITUZIONI_HTML:
        testo = espressione.sub(sostituto, testo)
    return testo


def _senza_font_esterni(testo):
    """Rimuove i tre <link> Google Fonts presenti nel golden 0.1.0 (F4)."""
    return re.sub(
        r'<link rel="preconnect" href="https://fonts\.googleapis\.com">\n'
        r'<link rel="preconnect" href="https://fonts\.gstatic\.com" crossorigin>\n'
        r'<link href="https://fonts\.googleapis\.com/[^"]+" rel="stylesheet">\n',
        "", testo)


def test_golden_html_senza_font_esterni_non_ha_url():
    vecchio = Path(GOLDEN_HTML).read_text(encoding="utf-8")
    assert "fonts.googleapis.com" in vecchio
    assert "https://" not in _senza_font_esterni(vecchio)


def _testo_020():
    buffer = Buffer()
    report.render(dati_golden(), buffer, lingua="it")
    buffer.close()
    return buffer.testo()


def test_golden_testo_differisce_solo_per_titoli_dinamici_e_zenodo():
    vecchio = Path(GOLDEN_TXT).read_text(encoding="utf-8")
    nuovo = _testo_020()
    attese = normalizza_testo(vecchio).splitlines()
    ottenute = normalizza_testo(nuovo).splitlines()
    assert len(attese) == len(ottenute)
    differenze = [(i, a, b) for i, (a, b) in enumerate(zip(attese, ottenute))
                  if a != b]
    assert len(differenze) == 3, differenze
    _i0, a0, b0 = differenze[0]
    assert a0 == "A) TRAFFICO REPO (6 progetti)"
    assert b0 == "A) TRAFFICO REPO (3 progetti)"
    _i1, a1, b1 = differenze[1]
    assert a1.startswith("   Stelle totali (6 repo):")
    assert b1 == a1.replace("(6 repo)", "(3 repo)")
    _i2, a2, b2 = differenze[2]
    assert a2.startswith("   TOTALE Zenodo (7 record):")
    assert b2 == a2.replace("(7 record)", "(8 record)")


def test_golden_html_invariato():
    vecchio = Path(GOLDEN_HTML).read_text(encoding="utf-8")
    nuovo = report_html.costruisci_html(dati_golden(), lingua="it")
    assert normalizza_html(nuovo) == normalizza_html(_senza_font_esterni(vecchio))


def test_golden_senza_placeholder_irrisolti():
    testo = _testo_020()
    assert "%(" not in testo
    assert "azione." not in testo


def test_golden_file_in_italiano():
    testo = _testo_020()
    assert "CHECK GITHUB — report di sola lettura (N47Lens)" in testo
    assert "F) SINTESI" in testo
    assert "RICHIEDE AZIONE?" in testo


def test_normalizzazione_neutralizza_i_campi_variabili():
    base = dati_golden()
    cont = core.Contatori()
    cont.chiamate = 7
    cont.rate_remaining = "10"
    cont.rate_limit = "60"
    variante = replace(base, avvio=datetime.datetime(2030, 1, 2, 3, 4),
                       durata_sec=1.0, versione="9.9.9", contatori=cont)
    testo_base = _testo_di(base)
    testo_variante = _testo_di(variante)
    assert normalizza_testo(testo_base) == normalizza_testo(testo_variante)
    assert normalizza_html(report_html.costruisci_html(base, lingua="it")) == \
        normalizza_html(report_html.costruisci_html(variante, lingua="it"))


def _testo_di(data):
    buffer = Buffer()
    report.render(data, buffer, lingua="it")
    buffer.close()
    return buffer.testo()
