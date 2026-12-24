# -*- coding: utf-8 -*-
"""Test F5 (0.3.0): finestra Tk vera della GUI desktop, in-process.

Compila i campi reali, preme «Analizza» con FakeClient iniettato, pompa gli
eventi fino a «completato», verifica barra 11/11, testo nel widget,
`salva_report` (.txt + .html), `apri_report_html` con `apri_url` finto,
salva/apri configurazione conservativo, validazioni, token assente,
anti-segreto (il token fittizio non compare in widget, report, TOML) e
`cli.main(["desktop", "--version"])` senza Tk.
Se tkinter o il display mancano, i test della finestra si saltano.
ZERO rete.
"""

import os
import sys
import time
import tomllib
from urllib.parse import urlparse

import pytest

QUI = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(os.path.dirname(QUI), "Script")
if SCRIPT not in sys.path:
    sys.path.insert(0, SCRIPT)

from n47lens import __version__, cli, config, core, credenziali  # noqa: E402
from n47lens.gui_desktop import modello  # noqa: E402
from n47lens.gui_desktop.modello import FormConfig  # noqa: E402
from n47lens.gui_desktop.motore import Motore  # noqa: E402

TOKEN_FINTO = "ghp_TESTONLY_finestra_0123456789abcdef"
GLOBALI = (
    "OWNER", "REPOS", "OWNERS", "GITHUB_GROUPS", "PYPI_PACKAGE", "PYPI_PACKAGES",
    "ZENODO_RECORDS", "OPENALEX_MAILTO", "ORCID", "CASI_SOTTOMISSIONE",
    "TERMINI_MENZIONI", "ARCHIVE_QUERIES", "REPORT_TITLE", "REPORT_LANGUAGE",
)


class FakeClient:
    """Client in memoria: 404 a tutto, senza attese e senza rete."""

    def __init__(self):
        self.contatori = core.Contatori()
        self.token = ""

    def get(self, url, token=None, params=None, raw_text=False,
            retry=True, non_github=False):
        return core.Esito(404, {"message": "not found"})


class DialoghiFinti:
    """Dialoghi registrati in memoria: nessuna finestra modale nei test."""

    def __init__(self):
        self.errori = []
        self.avvisi = []
        self.conferme = []
        self.risposta_conferma = True
        self.salva_da_restituire = []
        self.apri_da_restituire = []

    def errore(self, titolo, testo):
        self.errori.append(str(testo))

    def avviso(self, titolo, testo):
        self.avvisi.append(str(testo))

    def conferma(self, titolo, testo):
        self.conferme.append(str(testo))
        return self.risposta_conferma

    def chiedi_salva(self, titolo, nome_iniziale, tipi):
        return self.salva_da_restituire.pop(0) if self.salva_da_restituire else ""

    def chiedi_apri(self, titolo, tipi):
        return self.apri_da_restituire.pop(0) if self.apri_da_restituire else ""


def _isola(monkeypatch):
    for nome in GLOBALI:
        monkeypatch.setattr(config, nome, getattr(config, nome))


@pytest.fixture
def ambiente(tmp_path, monkeypatch):
    _isola(monkeypatch)
    monkeypatch.setattr(config, "ENV_PATHS", [str(tmp_path / "nessuno.env")])
    monkeypatch.delenv("GITHUB_TOKEN", raising=False)
    monkeypatch.delenv("GH_NOTIF_TOKEN", raising=False)
    monkeypatch.setattr(modello, "percorso_config",
                        lambda: tmp_path / "auto" / "n47lens.toml")
    monkeypatch.setattr(credenziali, "percorso_env",
                        lambda: tmp_path / "auto" / ".env")
    return tmp_path


@pytest.fixture
def crea_finestra(ambiente):
    import gc

    tk = pytest.importorskip("tkinter")
    from n47lens.gui_desktop import finestra as finestra_mod

    # Tk non e' thread-safe: il GC ciclico non deve deallocare oggetti Tk
    # mentre gira un thread worker. Si raccoglie solo nel main thread.
    gc.collect()
    gc.disable()
    create = []

    def _crea(motore=None, apri_url=None, dialoghi=None):
        try:
            fin = finestra_mod.FinestraDesktop(
                motore=motore, apri_url=apri_url, dialoghi=dialoghi)
        except tk.TclError as exc:
            pytest.skip("display assente: %s" % exc)
        create.append(fin)
        return fin

    yield _crea
    for fin in create:
        thread = getattr(fin._motore, "_thread", None)
        if thread is not None and thread.is_alive():
            thread.join(timeout=5)
        try:
            fin.destroy()
        except Exception:
            pass
    create.clear()
    gc.enable()
    gc.collect()


def _attendi(finestra, timeout=30):
    fine = time.monotonic() + timeout
    while finestra._stato == "in_corso" and time.monotonic() < fine:
        finestra.update()
        time.sleep(0.01)
    assert finestra._stato == "completato", finestra.etichetta_stato.cget("text")


def _compila(finestra, token=TOKEN_FINTO, ricorda=False):
    finestra.campo_owner.insert(0, "mario")
    finestra.campo_repos.insert("1.0", "progetto\nlibreria")
    finestra.campo_zenodo.insert("1.0", "123456 | release 1.0")
    finestra.campo_token.insert(0, token)
    if ricorda:
        finestra.check_ricorda.invoke()


def _testi_widget(finestra, esclusi=()):
    tk = pytest.importorskip("tkinter")
    testi = []

    def visita(widget):
        if widget in esclusi:
            return
        try:
            valore = widget.cget("text")
        except Exception:
            valore = None
        if valore:
            testi.append(str(valore))
        if isinstance(widget, tk.Text):
            testi.append(widget.get("1.0", "end"))
        for figlio in widget.winfo_children():
            visita(figlio)

    visita(finestra)
    return "\n".join(testi)


# ---------------------------------------------------------------- dispatcher

def test_cli_desktop_version_senza_tk(capsys):
    with pytest.raises(SystemExit) as exc:
        cli.main(["desktop", "--version"])
    assert exc.value.code == 0
    assert "n47lens desktop %s" % __version__ in capsys.readouterr().out


def test_cli_gui_resta_invariato():
    from n47lens import gui
    assert callable(gui.avvia)
    assert callable(cli.main)


# ---------------------------------------------------------------- percorso reale

def test_avvia_analisi_fasi_report_e_salvataggi(ambiente, crea_finestra):
    dialoghi = DialoghiFinti()
    urls = []
    fin = crea_finestra(motore=Motore(client=FakeClient()),
                        apri_url=urls.append, dialoghi=dialoghi)
    assert fin.title() == "N47Lens %s" % __version__
    assert fin.etichetta_stato_token.cget("text") == "Token: assente"
    _compila(fin)

    fin.avvia_analisi()
    assert fin._stato == "in_corso"
    assert fin.campo_owner.instate(["disabled"])
    assert fin.pulsante_analizza.instate(["disabled"])
    assert int(fin.barra["value"]) == 0

    _attendi(fin)
    assert int(fin.barra["value"]) == 11
    assert "11 di 11" in fin.etichetta_fase.cget("text")
    assert "Analisi completata in" in fin.etichetta_stato.cget("text")
    assert fin.campo_owner.instate(["!disabled"])
    assert fin.pulsante_analizza.instate(["!disabled"])
    assert fin.pulsante_salva_report.instate(["!disabled"])
    assert fin.pulsante_apri_html.instate(["!disabled"])
    testo = fin.testo_report.get("1.0", "end")
    assert "CHECK GITHUB" in testo
    assert "H) PYPI (pacchetto n/d)" in testo
    assert "   Nessun pacchetto PyPI configurato." in testo
    assert "   Pacchetto PyPI: non configurato." in testo

    automatico = ambiente / "auto" / "n47lens.toml"
    assert automatico.exists()
    data = tomllib.loads(automatico.read_text(encoding="utf-8"))
    assert data["github"] == {"owner": "mario",
                              "repos": ["progetto", "libreria"]}
    assert data["zenodo"]["records"] == [{"id": "123456", "label": "release 1.0"}]
    assert data["pypi"] == {"packages": []}
    assert data["report"]["language"] == "it"
    assert data["openalex"] == {"mailto": "", "orcid": ""}
    assert "token" not in automatico.read_text(encoding="utf-8").lower()

    percorso = fin.salva_report(ambiente / "report.txt")
    assert percorso == str(ambiente / "report.txt")
    assert (ambiente / "report.txt").exists()
    assert (ambiente / "report.html").exists()
    assert "CHECK GITHUB" in (ambiente / "report.txt").read_text(encoding="utf-8")
    assert "<html" in (ambiente / "report.html").read_text(encoding="utf-8").lower()
    assert "dati pubblici" in fin.etichetta_stato.cget("text")

    percorso_html = fin.apri_report_html()
    assert percorso_html == str(ambiente / "report.html")
    assert urls and urls[-1].startswith("file:")
    assert urlparse(urls[-1]).scheme == "file"
    assert urls[-1].endswith("report.html")

    # anti-segreto: il token non compare in widget (tranne il campo mascherato),
    # report .txt/.html, TOML automatico, titolo, etichette
    contenuti = [
        _testi_widget(fin, esclusi=(fin.campo_token,)),
        fin.title(),
        (ambiente / "report.txt").read_text(encoding="utf-8"),
        (ambiente / "report.html").read_text(encoding="utf-8"),
        automatico.read_text(encoding="utf-8"),
        " ".join(dialoghi.errori + dialoghi.avvisi + dialoghi.conferme),
    ]
    for contenuto in contenuti:
        assert TOKEN_FINTO not in contenuto
    assert str(fin.campo_token.cget("show")) == "•"
    assert not (ambiente / "auto" / ".env").exists()


def test_apri_html_temporaneo_senza_salvataggio(ambiente, crea_finestra):
    urls = []
    fin = crea_finestra(motore=Motore(client=FakeClient()),
                        apri_url=urls.append, dialoghi=DialoghiFinti())
    _compila(fin)
    fin.avvia_analisi()
    _attendi(fin)
    destinazione = fin.apri_report_html()
    try:
        assert destinazione.endswith("n47lens-report.html")
        assert os.path.exists(destinazione)
        assert urls and urls[-1].startswith("file:")
        assert urlparse(urls[-1]).scheme == "file"
    finally:
        fin._pulisci_temp()
    assert not os.path.exists(destinazione)


def test_ricorda_salva_token_solo_nel_env(ambiente, crea_finestra):
    fin = crea_finestra(motore=Motore(client=FakeClient()),
                        apri_url=lambda _u: True, dialoghi=DialoghiFinti())
    _compila(fin, ricorda=True)
    assert fin._ricorda() is True
    fin.avvia_analisi()
    _attendi(fin)
    env_file = ambiente / "auto" / ".env"
    assert env_file.exists()
    assert ("GITHUB_TOKEN=" + TOKEN_FINTO) in env_file.read_text(encoding="utf-8")
    automatico = (ambiente / "auto" / "n47lens.toml").read_text(encoding="utf-8")
    report = fin.testo_report.get("1.0", "end")
    assert TOKEN_FINTO not in automatico
    assert TOKEN_FINTO not in report


def test_pompa_eventi_non_blocca_a_coda_vuota(ambiente, crea_finestra):
    fin = crea_finestra(motore=Motore(client=FakeClient()),
                        apri_url=lambda _u: True, dialoghi=DialoghiFinti())
    inizio = time.monotonic()
    fin.pompa_eventi()
    assert time.monotonic() - inizio < 2


# ---------------------------------------------------------------- validazioni

def test_form_vuoto_blocca_analisi(ambiente, crea_finestra):
    dialoghi = DialoghiFinti()
    fin = crea_finestra(motore=Motore(client=FakeClient()),
                        apri_url=lambda _u: True, dialoghi=dialoghi)
    fin.avvia_analisi()
    assert fin._stato == "pronto"
    assert dialoghi.errori
    assert "Proprietario GitHub mancante" in dialoghi.errori[-1]
    assert "almeno un repository" in dialoghi.errori[-1]
    assert not (ambiente / "auto" / "n47lens.toml").exists()


def test_token_assente_blocca_analisi(ambiente, crea_finestra):
    dialoghi = DialoghiFinti()
    fin = crea_finestra(motore=Motore(client=FakeClient()),
                        apri_url=lambda _u: True, dialoghi=dialoghi)
    fin.campo_owner.insert(0, "mario")
    fin.campo_repos.insert("1.0", "progetto")
    fin.avvia_analisi()
    assert fin._stato == "pronto"
    assert any("Serve un token GitHub" in e for e in dialoghi.errori)
    assert (ambiente / "auto" / "n47lens.toml").exists()


def test_repo_con_slash_blocca_analisi(ambiente, crea_finestra):
    dialoghi = DialoghiFinti()
    fin = crea_finestra(motore=Motore(client=FakeClient()),
                        apri_url=lambda _u: True, dialoghi=dialoghi)
    fin.campo_owner.insert(0, "mario")
    fin.campo_repos.insert("1.0", "mario/progetto")
    fin.campo_token.insert(0, TOKEN_FINTO)
    fin.avvia_analisi()
    assert fin._stato == "pronto"
    assert any("non deve contenere" in e for e in dialoghi.errori)


# ---------------------------------------------------------------- config conservativa

TOML_BASE = """[report]
title = "Acme Lens"
language = "en"
output = "acme-report.txt"

[github]
owner = "Acme"
repos = ["uno", "due"]

[zenodo]
records = [{ id = "42", label = "record acme" }]

[pypi]
package = "acme-pkg"

[openalex]
mailto = "acme@example.org"
orcid = "0000-0000-0000-0000"

[submissions]
cases = [{ name = "JOSS", org = "openjournals", repo = "joss-reviews", number = 7, since = "2026-01-01" }]

[mentions]
terms = ["acme"]

[archive]
queries = [{ label = "acme", query = "\\"acme\\"" }]
"""


def test_apri_e_salva_configurazione_conservativa(ambiente, crea_finestra):
    dialoghi = DialoghiFinti()
    fin = crea_finestra(motore=Motore(client=FakeClient()),
                        apri_url=lambda _u: True, dialoghi=dialoghi)
    base_path = ambiente / "base.toml"
    base_path.write_text(TOML_BASE, encoding="utf-8")
    assert fin.apri_configurazione(str(base_path)) is True
    form = fin.leggi_form()
    assert form.owner == "Acme"
    assert form.repos == ["uno", "due"]
    assert form.zenodo_records == [("42", "record acme")]
    assert form.pypi_package == "acme-pkg"
    assert form.lingua == "en"
    assert fin.combo_lingua.get() == "English"
    assert "Sezioni avanzate conservate" in fin.etichetta_avvisi.cget("text")
    assert "openalex" in fin.etichetta_avvisi.cget("text")

    fin.campo_owner.delete(0, "end")
    fin.campo_owner.insert(0, "Mario")
    fin.combo_lingua.set("Italiano")
    uscita = ambiente / "uscita.toml"
    assert fin.salva_configurazione(str(uscita)) is True
    data = tomllib.loads(uscita.read_text(encoding="utf-8"))
    assert data["github"] == {"owner": "Mario", "repos": ["uno", "due"]}
    assert data["report"] == {"title": "Acme Lens", "language": "it",
                              "output": "acme-report.txt"}
    assert data["openalex"] == {"mailto": "acme@example.org",
                                "orcid": "0000-0000-0000-0000"}
    assert data["submissions"]["cases"][0]["name"] == "JOSS"
    assert data["mentions"] == {"terms": ["acme"]}
    assert data["archive"]["queries"][0]["label"] == "acme"
    assert config.valida(data).errori == []


def test_apri_configurazione_multi_owner_rifiutata(ambiente, crea_finestra):
    dialoghi = DialoghiFinti()
    fin = crea_finestra(motore=Motore(client=FakeClient()),
                        apri_url=lambda _u: True, dialoghi=dialoghi)
    path = ambiente / "multi.toml"
    path.write_text(
        '[[github.owners]]\nowner = "a"\nrepos = ["r1"]\n'
        '[[github.owners]]\nowner = "b"\nrepos = ["r2"]\n',
        encoding="utf-8")
    assert fin.apri_configurazione(str(path)) is False
    assert any("multi-proprietario" in e for e in dialoghi.errori)
    assert fin._base is None
    assert fin.campo_owner.get() == ""


def test_apri_configurazione_multi_package_rifiutata(ambiente, crea_finestra):
    dialoghi = DialoghiFinti()
    fin = crea_finestra(motore=Motore(client=FakeClient()),
                        apri_url=lambda _u: True, dialoghi=dialoghi)
    path = ambiente / "multi-pkg.toml"
    path.write_text('[pypi]\npackages = ["a", "b"]\n', encoding="utf-8")
    assert fin.apri_configurazione(str(path)) is False
    assert any("multi-pacchetto" in e for e in dialoghi.errori)


def test_apri_configurazione_invalida(ambiente, crea_finestra):
    dialoghi = DialoghiFinti()
    fin = crea_finestra(motore=Motore(client=FakeClient()),
                        apri_url=lambda _u: True, dialoghi=dialoghi)
    path = ambiente / "rotta.toml"
    path.write_text("[github\nowner =", encoding="utf-8")
    assert fin.apri_configurazione(str(path)) is False
    assert dialoghi.errori


def test_dialoghi_pulsanti_salva_e_apri(ambiente, crea_finestra):
    dialoghi = DialoghiFinti()
    urls = []
    fin = crea_finestra(motore=Motore(client=FakeClient()),
                        apri_url=urls.append, dialoghi=dialoghi)
    _compila(fin)
    fin.avvia_analisi()
    _attendi(fin)

    uscita_report = ambiente / "dal_dialogo.txt"
    dialoghi.salva_da_restituire.append(str(uscita_report))
    fin.pulsante_salva_report.invoke()
    assert uscita_report.exists()
    assert (ambiente / "dal_dialogo.html").exists()

    fin.pulsante_apri_html.invoke()
    assert urls and urlparse(urls[-1]).scheme == "file"

    uscita_config = ambiente / "config_dialogo.toml"
    dialoghi.salva_da_restituire.append(str(uscita_config))
    fin.pulsante_salva_config.invoke()
    assert uscita_config.exists()

    dialoghi.apri_da_restituire.append(str(uscita_config))
    fin.pulsante_apri_config.invoke()
    assert fin.leggi_form().owner == "mario"
    assert dialoghi.errori == []


# ---------------------------------------------------------------- stato token e chiusura

def test_carica_form_e_stato_token(ambiente, crea_finestra):
    credenziali.scrivi_token(TOKEN_FINTO, path=ambiente / "auto" / ".env")
    from n47lens import config as config_mod
    import pytest as _pytest
    mp = _pytest.MonkeyPatch()
    try:
        mp.setattr(config_mod, "ENV_PATHS", [str(ambiente / "auto" / ".env")])
        fin = crea_finestra(motore=Motore(client=FakeClient()),
                            apri_url=lambda _u: True, dialoghi=DialoghiFinti())
        assert fin.etichetta_stato_token.cget("text") == "Token: presente nel file"
        form = FormConfig(owner="Acme", repos=["a", "b"],
                          zenodo_records=[("9", "nove")], pypi_package="pkg",
                          lingua="en")
        fin.carica_form(form, base={"report": {"output": "x.txt"}})
        assert fin.leggi_form() == form
        assert fin.combo_lingua.get() == "English"
        assert "report.output" in fin.etichetta_avvisi.cget("text")
    finally:
        mp.undo()


def test_link_token_chiama_apri_url(ambiente, crea_finestra):
    urls = []
    fin = crea_finestra(motore=Motore(client=FakeClient()),
                        apri_url=urls.append, dialoghi=DialoghiFinti())
    fin._apri_link_token()
    assert urls and "github.com/settings/personal-access-tokens" in urls[0]


def test_on_chiudi_chiede_conferma_se_in_corso(ambiente, crea_finestra):
    import threading
    blocco = threading.Event()

    class FakeBloccante(FakeClient):
        def get(self, url, token=None, params=None, raw_text=False,
                retry=True, non_github=False):
            blocco.wait(timeout=5)
            return super().get(url)

    dialoghi = DialoghiFinti()
    fin = crea_finestra(motore=Motore(client=FakeBloccante()),
                        apri_url=lambda _u: True, dialoghi=dialoghi)
    _compila(fin)
    fin.avvia_analisi()
    assert fin._stato == "in_corso"
    dialoghi.risposta_conferma = False
    fin.on_chiudi()
    assert fin.winfo_exists() == 1
    assert dialoghi.conferme
    blocco.set()
    _attendi(fin)
    dialoghi.risposta_conferma = True
    fin.on_chiudi()
    assert not _esiste(fin)


def _esiste(finestra):
    try:
        return bool(finestra.winfo_exists())
    except Exception:
        return False
