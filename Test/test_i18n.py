# -*- coding: utf-8 -*-
"""Test i18n F1-F3: cataloghi IT/EN (testo e HTML), fallback, report inglese.

Verifica che `TESTI["it"]`/`TESTI["en"]` e `HTML["it"]`/`HTML["en"]` abbiano le
stesse chiavi e gli stessi placeholder (nome + specificatore di formato), che
non ci siano valori vuoti, che `t`/`t_html`/`lingua_valida` rispettino i
fallback, che `t_html` escapi i parametri e che il default di
`config.REPORT_LANGUAGE` sia `en` mentre `lingua="it"` produca l'italiano.
ZERO rete: solo cataloghi e ReportData sintetica.
"""

import datetime
import os
import re
import sys

import pytest

QUI = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(os.path.dirname(QUI), "Script")
for percorso in (SCRIPT, QUI):
    if percorso not in sys.path:
        sys.path.insert(0, percorso)

from genera_golden import dati_golden  # noqa: E402
from n47lens import config, report  # noqa: E402
from n47lens.i18n import (CATALOGHI, CATALOGHI_HTML, LINGUA_DEFAULT,  # noqa: E402
                          chiavi, chiavi_html, en, it, lingua_valida, t,
                          t_html)

PLACEHOLDER = re.compile(r"%\(([^)]+)\)([#0 +\-]?\d*(?:\.\d+)?[sdif%])")


def _testo(data, lingua):
    writer = report.MemoryWriter()
    report.render(data, writer, lingua=lingua)
    writer.close()
    return writer.testo()


def _placeholder(testo):
    return sorted(PLACEHOLDER.findall(testo))


# ---------------------------------------------------------------- cataloghi

def test_chiavi_it_en_allineate():
    assert set(it.TESTI) == set(en.TESTI)
    assert chiavi() == set(it.TESTI)


def test_chiavi_html_it_en_allineate():
    assert set(it.HTML) == set(en.HTML)
    assert chiavi_html() == set(it.HTML)


def test_nessuna_chiave_vuota():
    for lingua, catalogo in CATALOGHI.items():
        for chiave, valore in catalogo.items():
            assert isinstance(valore, str), (lingua, chiave)
            assert valore.strip(), (lingua, chiave)


def test_nessuna_chiave_html_vuota():
    for lingua, catalogo in CATALOGHI_HTML.items():
        for chiave, valore in catalogo.items():
            assert isinstance(valore, str), (lingua, chiave)
            assert valore.strip(), (lingua, chiave)


def test_placeholder_allineati_tra_lingue():
    for chiave in it.TESTI:
        assert _placeholder(it.TESTI[chiave]) == _placeholder(en.TESTI[chiave]), chiave


def test_placeholder_html_allineati_tra_lingue():
    for chiave in it.HTML:
        assert _placeholder(it.HTML[chiave]) == _placeholder(en.HTML[chiave]), chiave


def _valori_fittizi(testo):
    valori = {}
    for nome, specificatore in PLACEHOLDER.findall(testo):
        if specificatore.endswith(("d", "i")):
            valori[nome] = 1
        elif specificatore.endswith("f"):
            valori[nome] = 1.0
        else:
            valori[nome] = "x"
    return valori


@pytest.mark.parametrize("lingua", ["it", "en"])
def test_ogni_chiave_si_formatta_senza_placeholder_residui(lingua):
    for chiave, testo in CATALOGHI[lingua].items():
        uscita = t(lingua, chiave, **_valori_fittizi(testo))
        assert "%(" not in uscita, (chiave, uscita)


@pytest.mark.parametrize("lingua", ["it", "en"])
def test_ogni_chiave_html_si_formatta_senza_placeholder_residui(lingua):
    for chiave, testo in CATALOGHI_HTML[lingua].items():
        uscita = t_html(lingua, chiave, **_valori_fittizi(testo))
        assert "%(" not in uscita, (chiave, uscita)


def test_chiavi_azioni_presenti():
    attese = {
        "azione.commenti_nuovi",
        "azione.ci_falliti",
        "azione.notif_token_mancante",
        "azione.notifiche_non_accessibili",
        "azione.notifiche_non_lette",
    }
    assert attese <= chiavi()


# ---------------------------------------------------------------- lingua e fallback

@pytest.mark.parametrize("valore,atteso", [
    (None, "it"),
    ("", "it"),
    ("it", "it"),
    ("IT", "it"),
    (" en ", "en"),
    ("fr", "it"),
    (123, "it"),
])
def test_lingua_valida(valore, atteso):
    assert lingua_valida(valore) == atteso


def test_t_fallback_italiano_e_chiave_visibile():
    assert t("fr", "f.titolo") == "F) SINTESI"
    assert t("en", "f.titolo") == "F) SUMMARY"
    assert t("it", "chiave.inesistente") == "chiave.inesistente"


def test_t_parametri():
    assert (t("it", "chiusura.chiamate", n=5)
            == "Chiamate HTTP totali: 5 (incluse le ripetizioni da retry)")
    assert (t("en", "chiusura.chiamate", n=5)
            == "Total HTTP calls: 5 (including retry repetitions)")


def test_t_html_escapa_i_parametri():
    uscita = t_html("it", "a.repo_errore", status=500, msg='<b>"x" & \'y\'</b>')
    assert "HTTP 500" in uscita
    assert "&lt;b&gt;" in uscita
    assert "&quot;x&quot;" in uscita
    assert "&amp;" in uscita
    assert "<b>" not in uscita


def test_t_html_lascia_i_numeri_per_i_formati_d():
    uscita = t_html("it", "e.non_accessibile", status=403, msg="")
    assert uscita == "   NOTIFICHE: non accessibile (HTTP 403)"


def test_t_html_catalogo_html_escapa_i_parametri():
    uscita = t_html("it", "html.b.errore_issue", status=500,
                    msg='<b>"x" & \'y\'</b>')
    assert "HTTP 500" in uscita
    assert "&lt;b&gt;" in uscita
    assert "&quot;x&quot;" in uscita
    assert "&amp;" in uscita
    assert "<b>" not in uscita


def test_t_html_fallback_italiano_per_lingua_ignota():
    assert t_html("fr", "html.stato.ok") == "OK"
    assert t_html("en", "html.stato.ok") == "OK"


# ---------------------------------------------------------------- durata

@pytest.mark.parametrize("secondi,it_testo,en_testo", [
    (None, "n/d", "n/a"),
    (172800, "2.0 giorni", "2.0 days"),
    (259200, "3.0 giorni", "3.0 days"),
])
def test_fmt_durata_lingua(secondi, it_testo, en_testo):
    assert report.fmt_durata(secondi, "it") == it_testo
    assert report.fmt_durata(secondi, "en") == en_testo


def test_fmt_durata_default_italiano():
    assert report.fmt_durata(None) == "n/d"
    assert report.fmt_durata(172800) == "2.0 giorni"


# ---------------------------------------------------------------- report EN

TITOLI_EN = [
    "GITHUB CHECK — read-only report (N47Lens)",
    "A) REPO TRAFFIC (3 projects)",
    "B) SUBMISSIONS (JOSS, pyOpenSci)",
    "C) MENTIONS (search API; Strugiss repos excluded)",
    "D) CI / ACTIONS (last 2 runs per workflow)",
    "E) NOTIFICATIONS (GH_NOTIF_TOKEN token)",
    "F) SUMMARY",
    "G) ZENODO (public records, no token)",
    "H) PYPI (package %s)" % config.PYPI_PACKAGE,
    "I) CITATIONS (OpenAlex)",
    "J) CHAOSS-LITE (bus factor, release frequency, issue times)",
    "K) EXTERNAL MENTIONS (Hacker News, Ecosyste.ms, Internet Archive)",
    "ACTION REQUIRED?",
    "GitHub rate limit (last call):",
    "Total HTTP calls:",
]

MARCATORI_ITALIANI = [
    "CHECK GITHUB",
    "TRAFFICO REPO",
    "SOTTOMISSIONI",
    "MENZIONI ESTERNE",
    "SINTESI",
    "RICHIEDE AZIONE",
    "Data esecuzione",
    "Copia del report salvata",
    "residui su",
    "nessuna azione richiesta",
    "TOTALE Zenodo",
    "Dati non raccolti",
    "Non raccolto (raccolta",
    "Chiamate HTTP totali",
]


def test_report_en_interamente_in_inglese():
    data = dati_golden()
    data.azioni = [
        report.Azione("commenti_nuovi", {"nome": "JOSS", "num": 11102,
                                         "nuovi": 2, "soglia": "2026-08-07"}),
        report.Azione("notifiche_non_lette", {"n": 1}),
    ]
    testo = _testo(data, "en")
    for titolo in TITOLI_EN:
        assert titolo in testo, titolo
    for vietato in MARCATORI_ITALIANI:
        assert vietato not in testo, vietato
    assert "%(" not in testo


def test_copia_en_con_path():
    writer = report.MemoryWriter("report.txt")
    report.render(dati_golden(), writer, lingua="en")
    assert "Report copy saved to: report.txt" in writer.testo()


def test_report_it_invariato_nelle_etichette():
    testo = _testo(dati_golden(), "it")
    assert "CHECK GITHUB — report di sola lettura (N47Lens)" in testo
    assert "A) TRAFFICO REPO (3 progetti)" in testo
    assert "F) SINTESI" in testo
    assert "RICHIEDE AZIONE?" in testo
    assert "TOTALE Zenodo (8 record)" in testo


# ---------------------------------------------------------------- azioni

def test_azione_str_italiana_e_traduzione_en():
    azione = report.Azione("commenti_nuovi", {
        "nome": "JOSS", "num": 11102, "nuovi": 2, "soglia": "2026-08-07"})
    assert isinstance(azione, str)
    assert str(azione) == "JOSS #11102: 2 commenti nuovi dopo il 2026-08-07"
    data = report.ReportData(repos=[], sottomissioni=[], menzioni=[],
                             azioni=[azione])
    assert ("   - SI: JOSS #11102: 2 commenti nuovi dopo il 2026-08-07"
            in _testo(data, "it"))
    assert ("   - YES: JOSS #11102: 2 new comments after 2026-08-07"
            in _testo(data, "en"))


def test_azione_stringa_semplice_fallback():
    data = report.ReportData(repos=[], sottomissioni=[], menzioni=[],
                             azioni=["azione legacy"])
    assert "   - SI: azione legacy" in _testo(data, "it")
    assert "   - YES: azione legacy" in _testo(data, "en")


def test_render_usa_la_lingua_della_configurazione(monkeypatch):
    monkeypatch.setattr(config, "REPORT_LANGUAGE", "en")
    data = report.ReportData(repos=[], sottomissioni=[], menzioni=[])
    assert "GITHUB CHECK — read-only report (N47Lens)" in _testo(data, None)


def test_esito_notifiche_tradotto():
    data = report.ReportData(repos=[], sottomissioni=[], menzioni=[],
                             avvio=datetime.datetime(2026, 9, 17, 12, 0),
                             esito_notifiche="assente")
    assert "(accesso: assente)" in _testo(data, "it")
    assert "(access: missing)" in _testo(data, "en")


def test_memory_writer_interfaccia_e_lingua_esplicita():
    writer = report.MemoryWriter(path="memoria.txt")
    report.render(report.ReportData(repos=[], sottomissioni=[], menzioni=[]),
                  writer, lingua="it")
    assert writer.path == "memoria.txt"
    assert writer.testo().startswith("CHECK GITHUB — report")
    assert writer.testo().endswith("Copia del report salvata in: memoria.txt\n")
    writer.close()
    # `LINGUA_DEFAULT` resta il fallback dei cataloghi (italiano); il default
    # del report vive in `config.REPORT_LANGUAGE` ed è inglese da F3.
    assert LINGUA_DEFAULT == "it"
    assert config.REPORT_LANGUAGE == "en"


def test_render_default_config_en_senza_lingua():
    writer = report.MemoryWriter(path="default_en.txt")
    report.render(report.ReportData(repos=[], sottomissioni=[], menzioni=[]),
                  writer)
    testo = writer.testo()
    writer.close()
    assert testo.startswith("GITHUB CHECK — read-only report (N47Lens)")
    assert testo.endswith("Report copy saved to: default_en.txt\n")
    assert "CHECK GITHUB" not in testo
    assert "Copia del report salvata" not in testo


def test_chiavi_fonti_facoltative_presenti():
    testo = {"h.nessun_pacchetto", "k.eco_pkg_non_configurato"}
    assert testo <= set(it.TESTI)
    assert testo <= set(en.TESTI)
    assert "html.h.non_configurato" in it.HTML
    assert "html.h.non_configurato" in en.HTML
