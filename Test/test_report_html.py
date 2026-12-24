# -*- coding: utf-8 -*-
"""Test unitari di n47lens.report_html (F4-A): pagina HTML di sola lettura.

Coprono: scrittura utf-8/LF e ritorno di `render_html`, bilanciamento dei tag con
`html.parser.HTMLParser`, presenza e ordine delle sezioni A-K con indice, escape
di `< > & " '` sui dati dinamici (titoli, commenti, login), badge semantici per
403/429/404, viste None senza "None" visibile, `<details>` nella sezione A,
palette e font di sistema, catalogo IT/EN con `lang` coerente, zero risorse
esterne (nessun `http://`/`https://` in link/script/img), determinismo della
resa, integrazione con `cli.main` (html accanto al .txt; errore HTML non
fatale) e invarianza del report testuale. ZERO rete, mai token reali (solo
segnaposto): dataclass in memoria e tmp_path.
Eseguibile con `python -m pytest Test\\test_report_html.py -q`.
"""

import contextlib
import datetime
import io
import os
import re
import sys
from html.parser import HTMLParser
from types import SimpleNamespace
from unittest.mock import patch

QUI = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(os.path.dirname(QUI), "Script")
if SCRIPT not in sys.path:
    sys.path.insert(0, SCRIPT)

from n47lens import cli, config, core, report, report_html
from n47lens.archive_api import (ArchiveItemVista, ArchiveQueryVista,
                                        ArchiveReportVista)
from n47lens.ecosystems_api import (EcoPacchettoVista, EcoRepoVista,
                                           EcosystemsReportVista)
from n47lens.github_api import (BusFactorVista, ChaossVista, CommitVista,
                                       FrequenzaVista, IssueAperteVista,
                                       JobFallitoVista, MenzioniVista,
                                       NotificheVista, ReleaseVista, RepoVista,
                                       RunVista, SottomissioneVista,
                                       TrafficoVista, WorkflowVista)
from n47lens.hn_api import HnHitVista, HnReportVista, HnVista
from n47lens.openalex_api import AutoreVista, LavoroVista, OpenAlexVista
from n47lens.pypi_api import (PypiMetaVista, PypiOverallVista,
                                     PypiRecentVista)
from n47lens.zenodo_api import ZenodoReportVista, ZenodoVista

LOG = "setup ok\n##[error]test_x fallito\nfine\n"
TITOLI = [
    "A) TRAFFICO REPO",
    "B) SOTTOMISSIONI",
    "C) MENZIONI",
    "D) CI / ACTIONS",
    "E) NOTIFICHE",
    "F) SINTESI",
    "G) ZENODO",
    "H) PYPI",
    "I) CITAZIONI",
    "J) CHAOSS-LITE",
    "K) MENZIONI ESTERNE (Hacker News, Ecosyste.ms, Internet Archive)",
]
LETTERE = list("abcdefghijk")


class ControlloTag(HTMLParser):
    """Parser di test: verifica che ogni tag aperto sia chiuso nello stesso ordine."""

    VOID = {"meta", "link", "br", "hr", "img", "input", "source", "area",
            "base", "col", "embed", "param", "track", "wbr"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.errori = []

    def handle_starttag(self, tag, attrs):
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        return

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if not self.stack:
            self.errori.append("chiusura senza apertura: </%s>" % tag)
            return
        if self.stack[-1] != tag:
            self.errori.append("atteso </%s>, trovato </%s>" % (self.stack[-1], tag))
            return
        self.stack.pop()


class RisorseEsterne(HTMLParser):
    """Raccoglie href/src di <link>, <script> e <img> per il test «zero rete»."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.risorse = []

    def handle_starttag(self, tag, attrs):
        if tag not in ("link", "script", "img"):
            return
        for nome, valore in attrs:
            if nome in ("href", "src") and valore:
                self.risorse.append(valore)

    handle_startendtag = handle_starttag


def _data_minima(**kw):
    base = dict(repos=[], sottomissioni=[], menzioni=[])
    base.update(kw)
    return report.ReportData(**base)


def _contatori(chiamate=42):
    cont = core.Contatori()
    cont.chiamate = chiamate
    cont.rate_remaining = "55"
    cont.rate_limit = "60"
    return cont


def _repo_ok(nome="N47Lab"):
    return report.RepoTrafficoVista(
        nome,
        RepoVista(core.Esito(200, {}), stelle=7, fork=2, watchers=3,
                  push="2026-09-16T08:00:00Z", creato="2026-01-15T10:30:00Z",
                  visibilita="public", archiviato=False),
        IssueAperteVista(core.Esito(200, []), n_issue=2, n_pr=1, troncato=True),
        ReleaseVista(core.Esito(200, []),
                     voci=[("v1.0.0", "2026-08-01T12:00:00Z", 2, 8)],
                     download_totali=8, date=["2026-08-01T12:00:00Z"]),
        TrafficoVista(core.Esito(200, {}), totali=120, unici=45),
        TrafficoVista(core.Esito(200, {}), totali=10, unici=5),
        CommitVista(core.Esito(200, [{}]), data="2026-09-15T19:42:00Z",
                    messaggio="Fix bug"))


def _rc(nome, workflows):
    return SimpleNamespace(nome=nome, workflows=workflows)


def _wc(vista, runs):
    return SimpleNamespace(vista=vista, runs=runs)


def _runc(vista, jobs):
    return SimpleNamespace(vista=vista, jobs=jobs)


def _jc(vista, log):
    return SimpleNamespace(vista=vista, log=log)


def _caso(vista, nome="JOSS", org="openjournals", repo="joss-reviews", num=11102,
          soglia="2026-08-07"):
    return report.SottomissioneCasoVista(nome, org, repo, num, soglia, vista)


def _data_ricca():
    wf_ok = WorkflowVista(core.Esito(200, {}), "CI", ".github/workflows/ci.yml",
                          "active", 99)
    run_ok = RunVista(core.Esito(200, {}), 41, "CI", "main", "success",
                      "2026-09-10T10:00:00Z", 9002)
    run_ko = RunVista(core.Esito(200, {}), 42, "CI", "main", "failure",
                      "2026-09-16T10:00:00Z", 9001)
    ci = [_rc("N47Lab", [
        _wc(wf_ok, [
            _runc(run_ok, []),
            _runc(run_ko, [
                _jc(JobFallitoVista(core.Esito(200, {}), "pytest", "Run pytest", 7001),
                    core.Esito(200, LOG)),
                _jc(JobFallitoVista(core.Esito(200, {}), "docs", "-", 7002), None),
            ]),
        ]),
    ])]
    sottomissione = SottomissioneVista(
        core.Esito(200, {}), titolo="Titolo", stato="open",
        label=["0/pre-review-checks"], creato="2026-08-07T00:00:00Z",
        aggiornato="2026-08-08T00:00:00Z", commenti=2,
        esito_commenti=core.Esito(200, [{}]), commenti_letti=2,
        ultimi=[("2026-08-12T15:30:00Z", "referee", "corpo", True)],
        soglia_dt="2026-08-08T00:00:00+00:00", nuovi=1)
    menzioni = [MenzioniVista(termine="Strugiss", ok_ricerca=True, totale=5,
                              esterni_count=1,
                              voci=[("esterno/repo", "Issue", 5, "titolo", "open",
                                     "2026-09-01T10:00:00Z")], altri=1)]
    notifiche = NotificheVista(
        esito=core.Esito(200, []), esito_accesso="OK", totale=2, non_lette=1,
        voci=[("NUOVA", "Issue", "Titolo", "esterno/repo", "2026-09-14T00:00:00Z")])
    zenodo = ZenodoReportVista(
        viste=[ZenodoVista(core.Esito(200, {}), titolo="Record",
                           pubblicazione="2026-08-14", versione="v1", views=10,
                           uniche=5, download=3, unici=2),
               ZenodoVista(core.Esito(500, {"message": "boom"}))],
        tot_download=3, tot_views=10, tot_uniche=5)
    openalex = OpenAlexVista(
        autore=AutoreVista(core.Esito(200, {}), nome="N47", lavori=5, citazioni=9,
                           trovato=True),
        voci=[("10.5281/zenodo.1", "PRL",
               LavoroVista(core.Esito(200, {}), doi="10.5281/zenodo.1",
                           titolo="Titolo", anno=2026, citazioni=3, trovato=True)),
              ("10.5281/zenodo.2", "altro", None)],
        trovati=1, citazioni_totali=3)
    chaoss = [("N47Lab", ChaossVista(
        esito=core.Esito(200, {}),
        bus_factor=BusFactorVista(n=3, top_login="Strugiss", top_commit=50,
                                  top_quota=50.0),
        frequenza=FrequenzaVista(n=3, media_sec=108000.0, min_sec=43200.0,
                                 max_sec=172800.0),
        esito_issue=core.Esito(200, [{"number": 1}]),
        totali=10, chiuse=5, closure_ratio=50.0, campione=10,
        tempo_mediano_sec=216000.0, senza_risposta=2, prima_num=1,
        prima_data="2026-08-01T00:00:00Z", prima_titolo="Prima"))]
    hn = HnReportVista(
        viste=[HnVista("N47Lab", core.Esito(200, {}), nb_hits=4, rilevanti=2,
                       voci=[HnHitVista(objectID="1", titolo="Post",
                                        created_at="2026-09-16T10:00:00Z",
                                        punti=5, commenti=2)])],
        dedup_totali=2)
    ecosystems = EcosystemsReportVista(
        repos=[("N47Lab", EcoRepoVista(core.Esito(200, {}), stelle=7, fork=2,
                                       issue_aperte=1, licenza="MIT",
                                       sincronizzato="2026-09-16T08:00:00Z")),
               ("X", EcoRepoVista(core.Esito(404, {"message": "Not Found"})))],
        pacchetto=EcoPacchettoVista(core.Esito(200, {}), nome=config.PYPI_PACKAGE))
    archive = ArchiveReportVista(
        viste=[ArchiveQueryVista("DOI PRL", '"x"', core.Esito(200, {}), num_found=4,
                                 items=[ArchiveItemVista(identifier="a",
                                                         titolo="Titolo",
                                                         data="2026-01-02")])],
        tot_found=4, tot_items=1)
    return _data_minima(
        repos=[_repo_ok()], sottomissioni=[_caso(sottomissione)], menzioni=menzioni,
        ci=ci, notifiche=notifiche,
        statistiche={"stelle": 7, "fork": 2, "download": 8, "issue_aperte": 2,
                     "pr_aperte": 1, "notifiche_totali": 2, "notifiche_unread": 1},
        esito_notifiche="OK", zenodo=zenodo,
        pypi_recenti=PypiRecentVista(core.Esito(200, {}), last_day=1, last_week=7,
                                     last_month=30),
        pypi_complessivo=PypiOverallVista(core.Esito(200, {}), totale=123,
                                          date_min="2026-08-01",
                                          date_max="2026-09-01"),
        pypi_meta=PypiMetaVista(core.Esito(200, {}), versione="0.2.3",
                                requires_python=">=3.9",
                                upload="2026-08-10T00:00:00Z"),
        openalex=openalex, chaoss=chaoss, hn=hn, ecosystems=ecosystems,
        archive=archive, azioni=[], contatori=_contatori(),
        avvio=datetime.datetime(2026, 9, 17, 12, 0, 0), durata_sec=120.0,
        token_caratteri=20, notif_token_caratteri=15, client_usato="requests",
        versione="1.0.0")


def _strip_tag(html):
    """Testo visibile approssimato: via il CSS inline e i tag."""
    senza_css = re.sub(r"<style>.*?</style>", " ", html, flags=re.S)
    return re.sub(r"<[^>]+>", " ", senza_css)


# ---------------------------------------------------------------- render_html

def test_render_html_scrive_e_ritorna(tmp_path):
    path = tmp_path / "report.html"
    data = _data_minima(avvio=datetime.datetime(2026, 9, 17, 12, 0, 0))
    ritorno = report_html.render_html(data, str(path), lingua="it")
    assert path.exists()
    contenuto = path.read_text(encoding="utf-8")
    assert ritorno == contenuto
    assert b"\r\n" not in path.read_bytes()
    assert contenuto.startswith("<!doctype html>")
    assert '<meta charset="utf-8">' in contenuto
    assert '<html lang="it">' in contenuto
    assert "<title>N47Lens — Report del 2026-09-17 12:00</title>" in contenuto


def test_tag_bilanciati(tmp_path):
    for data in (_data_minima(), _data_ricca()):
        for lingua in ("it", "en"):
            html = report_html.costruisci_html(data, lingua=lingua)
            parser = ControlloTag()
            parser.feed(html)
            parser.close()
            assert parser.errori == []
            assert parser.stack == []


def test_sezioni_a_k_e_indice(tmp_path):
    html = report_html.costruisci_html(_data_minima(), lingua="it")
    posizioni = [html.index('id="%s"' % lettera) for lettera in LETTERE]
    assert posizioni == sorted(posizioni)
    for lettera in LETTERE:
        assert html.count('id="%s"' % lettera) == 1
    nav = re.search(r'<nav class="indice">.*?</nav>', html, re.S).group(0)
    assert nav.count("<li>") == 11
    assert re.findall(r'href="#([a-k])"', nav) == LETTERE
    for lettera in LETTERE:
        assert "%s · " % lettera.upper() in nav


def test_escape_contenuti_dinamici(tmp_path):
    malevolo = "<script>alert(\"x\")&'</script>"
    vista = SottomissioneVista(
        core.Esito(200, {}), titolo=malevolo, stato="open", label=[malevolo],
        creato="2026-08-07T00:00:00Z", aggiornato="2026-08-08T00:00:00Z",
        commenti=1, esito_commenti=core.Esito(200, [{}]), commenti_letti=1,
        ultimi=[("2026-08-12T15:30:00Z", malevolo, malevolo, True)],
        soglia_dt="2026-08-08T00:00:00+00:00", nuovi=1)
    notifiche = NotificheVista(
        esito=core.Esito(200, []), esito_accesso="OK", totale=1, non_lette=1,
        voci=[("NUOVA", "Issue", malevolo, "esterno/repo", "2026-09-14T00:00:00Z")])
    html = report_html.costruisci_html(
        _data_minima(sottomissioni=[_caso(vista)], notifiche=notifiche))
    assert malevolo not in html
    assert "<script" not in html.lower()
    assert "&lt;script&gt;" in html
    assert "&amp;" in html
    assert "&quot;" in html
    assert "&#x27;" in html


def test_badge_errore_403(tmp_path):
    vista = NotificheVista(esito=core.Esito(403, {"message": "no"}),
                           esito_accesso="HTTP 403")
    azione = "Notifiche: GH_NOTIF_TOKEN non accessibile (HTTP 403)"
    html = report_html.costruisci_html(
        _data_minima(notifiche=vista, esito_notifiche="HTTP 403", azioni=[azione]),
        lingua="it")
    assert 'class="badge b-err"' in html
    assert "rigenerare" in html
    assert "GH_NOTIF_TOKEN" in html
    assert 'class="tag tag-err"' in html
    assert "403" in html


def test_badge_rate_limit_429(tmp_path):
    data = _data_minima(
        pypi_recenti=PypiRecentVista(core.Esito(429, {"message": "rate"}),
                                     retry_avvenuto=True),
        pypi_complessivo=PypiOverallVista(core.Esito(429, {"message": "rate"}),
                                          retry_avvenuto=True))
    html = report_html.costruisci_html(data, lingua="it")
    assert 'class="badge b-mid"' in html
    assert "riprovare più tardi" in html
    assert "429" in html


def test_badge_404_neutro(tmp_path):
    eco = EcosystemsReportVista(
        repos=[("N47Lab", EcoRepoVista(core.Esito(404, {"message": "Not Found"})))],
        pacchetto=None)
    html = report_html.costruisci_html(_data_minima(ecosystems=eco), lingua="it")
    assert 'class="badge b-neutro"' in html
    assert "non indicizzato" in html
    assert "404" in html


def test_viste_none_nessuna_eccezione(tmp_path):
    html = report_html.costruisci_html(_data_minima(), lingua="it")
    for lettera in LETTERE:
        assert 'id="%s"' % lettera in html
    visibile = _strip_tag(html)
    assert "None" not in visibile
    assert "n/d" in visibile


def test_details_mockup(tmp_path):
    html = report_html.costruisci_html(_data_minima(repos=[_repo_ok()]))
    sez_a = html.split('id="a"', 1)[1].split('id="b"', 1)[0]
    assert "<details>" in sez_a
    assert "<summary>" in sez_a and "</summary>" in sez_a
    assert html.count("<details>") == 1
    assert html.count("</details>") == 1


def test_palette_e_font_di_sistema(tmp_path):
    html = report_html.costruisci_html(_data_minima(), lingua="it")
    assert "fonts.googleapis.com" not in html
    assert "fonts.gstatic.com" not in html
    assert "'Segoe UI'" in html
    assert "Consolas" in html
    assert "'Courier New'" in html
    assert "#f7f6f2" in html
    assert "#f0b429" in html
    assert "#b42342" not in html
    assert "#b42318" in html
    assert "@media print" in html


def test_nessuna_risorsa_esterna(tmp_path):
    for data in (_data_minima(), _data_ricca()):
        for lingua in ("it", "en"):
            html = report_html.costruisci_html(data, lingua=lingua)
            parser = RisorseEsterne()
            parser.feed(html)
            parser.close()
            for risorsa in parser.risorse:
                assert not risorsa.lower().startswith(("http://", "https://", "//")), \
                    (lingua, risorsa)
            assert "http://" not in html.lower()
            assert "https://" not in html.lower()


def test_html_default_en(tmp_path):
    html = report_html.costruisci_html(
        _data_minima(avvio=datetime.datetime(2026, 9, 17, 12, 0, 0)))
    assert '<html lang="en">' in html
    assert "<title>N47Lens — Report for 2026-09-17 12:00</title>" in html
    assert "Action required? No — no action required" in html
    assert "Repo traffic — 0 projects" in html
    assert "Richiede azione" not in html


def test_html_italiano_con_lingua_esplicita(tmp_path):
    html = report_html.costruisci_html(_data_minima(), lingua="it")
    assert '<html lang="it">' in html
    assert "Richiede azione? No — nessuna azione richiesta" in html
    assert "Traffico repo — 0 progetti" in html


def test_html_en_ricco_senza_marcatori_italiani(tmp_path):
    html = report_html.costruisci_html(_data_ricca(), lingua="en")
    assert '<html lang="en">' in html
    for vietato in ("Richiede azione", "Nessun repo", "Raccolta non eseguita",
                    "Dettaglio release", "Report generato", "Copia testuale",
                    "non indicizzato", "riprovare più tardi"):
        assert vietato not in html, vietato
    assert "%(" not in html


def test_determinismo():
    data = _data_ricca()
    primo = report_html.costruisci_html(data, "report.html")
    secondo = report_html.costruisci_html(data, "report.html")
    assert primo == secondo


# ---------------------------------------------------------------- integrazione cli

def _prepara_main(tmp_path, monkeypatch, data):
    env_path = tmp_path / "prova.env"
    env_path.write_text("GITHUB_TOKEN=token-di-prova\n"
                        "GH_NOTIF_TOKEN=notif-di-prova\n", encoding="utf-8")
    report_path = tmp_path / "report.txt"
    monkeypatch.setattr(cli.config, "ENV_PATH", str(env_path))
    monkeypatch.setattr(cli.config, "ENV_PATHS", [str(env_path)])
    monkeypatch.setattr(cli.config, "REPORT_PATH", str(report_path))
    # F3: default `en`; questi test di integrazione verificano l'HTML italiano.
    monkeypatch.setattr(cli.config, "REPORT_LANGUAGE", "it")
    return report_path


def test_cli_genera_html_accanto(tmp_path, monkeypatch, capsys):
    data = _data_minima(avvio=datetime.datetime(2026, 9, 17, 12, 0, 0))
    report_path = _prepara_main(tmp_path, monkeypatch, data)

    html = report_html.costruisci_html(
        data, path=str(tmp_path / "report.html"), lingua="it")

    with patch.object(cli.runner, "esegui", return_value=cli.runner.RisultatoRun(
            data=data, testo="RENDER-FINTO\n", html=html)):
        codice = cli.main()

    assert codice == 0
    assert report_path.read_text(encoding="utf-8") == "RENDER-FINTO\n"
    html_path = tmp_path / "report.html"
    assert html_path.exists()
    contenuto = html_path.read_text(encoding="utf-8")
    assert contenuto.startswith("<!doctype html>")
    assert "Copia testuale salvata in:" in contenuto
    assert str(report_path).endswith(".txt")
    out = capsys.readouterr().out
    assert "AVVISO: report HTML" not in out


def test_cli_html_fallisce_non_rompe(tmp_path, monkeypatch, capsys):
    data = _data_minima(avvio=datetime.datetime(2026, 9, 17, 12, 0, 0))
    report_path = _prepara_main(tmp_path, monkeypatch, data)

    with patch.object(cli.runner, "esegui", return_value=cli.runner.RisultatoRun(
            data=data, testo="TESTO-COMPLETO\n", html=None,
            html_errore="OSError: disco pieno")):
        codice = cli.main()

    assert codice == 0
    assert report_path.read_text(encoding="utf-8") == "TESTO-COMPLETO\n"
    assert not (tmp_path / "report.html").exists()
    out = capsys.readouterr().out
    assert "AVVISO: report HTML non generato (OSError: disco pieno)" in out


# ---------------------------------------------------------------- invarianza testo

def test_testo_invariato(tmp_path):
    path = tmp_path / "report.txt"
    data = _data_minima(avvio=datetime.datetime(2026, 9, 17, 12, 0, 0))
    writer = report.Writer(str(path))
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            report.render(data, writer, lingua="it")
    finally:
        writer.close()
    prima_bytes = path.read_bytes()
    prima = path.read_text(encoding="utf-8")
    assert prima.startswith("CHECK GITHUB — report di sola lettura (N47Lens)\n")
    assert "Data esecuzione: 2026-09-17 12:00 (locale)\n" in prima
    righe = prima.splitlines()
    assert righe[-1] == "Copia del report salvata in: %s" % path
    posizioni = [prima.find(titolo) for titolo in TITOLI]
    assert all(p >= 0 for p in posizioni)
    assert posizioni == sorted(posizioni)

    report_html.render_html(data, str(tmp_path / "report.html"))
    assert path.read_bytes() == prima_bytes


# ---------------------------------------------------------------- fonti facoltative

def test_sez_h_senza_pacchetti(monkeypatch):
    monkeypatch.setattr(config, "PYPI_PACKAGE", "")
    stato, corpo = report_html._sez_h(_data_minima(pypi=[]), "it")
    assert stato == ("neutro", "Nessun pacchetto PyPI configurato.")
    assert "Nessun pacchetto PyPI configurato." in corpo
    assert "non raccolta" not in corpo
    assert "Raccolta non eseguita." not in corpo
    assert "PyPI - pacchetto" in corpo or "PyPI — pacchetto" in corpo


def test_sez_h_senza_pacchetti_en(monkeypatch):
    monkeypatch.setattr(config, "PYPI_PACKAGE", "")
    stato, corpo = report_html._sez_h(_data_minima(pypi=[]), "en")
    assert stato == ("neutro", "No PyPI package configured.")
    assert "No PyPI package configured." in corpo
