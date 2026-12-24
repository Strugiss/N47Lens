# -*- coding: utf-8 -*-
"""Test unitari di n47lens.report (F2, estesi F3): Writer, formattatori, render A-K.

Coprono il doppio output video+file del Writer (encoding utf-8, chiusura),
fmt_date/data_solo/fmt_durata ai casi limite, l'ordine delle sezioni A-K con la
chiusura a 3 righe, i rami principali di ogni sezione e la robustezza del render
con viste None o in errore (mai eccezioni). La sezione K (F3) e' coperta con i
tre sotto-blocchi (Hacker News, Ecosyste.ms, Internet Archive), viste None,
viste in errore, conteggi/top e invarianza di A-J. ZERO rete: solo dataclass,
Esito finti e contatori in memoria.
Eseguibile con `python -m pytest Test\\test_report.py -q`.
"""

import contextlib
import datetime
import io
import os
import sys
from types import SimpleNamespace

import pytest

QUI = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(os.path.dirname(QUI), "Script")
if SCRIPT not in sys.path:
    sys.path.insert(0, SCRIPT)

from n47lens import config, core, report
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


def _data_minima(**kw):
    base = dict(repos=[], sottomissioni=[], menzioni=[])
    base.update(kw)
    return report.ReportData(**base)


def _render_testo(data, tmp_path, nome="report.txt"):
    """render italiano su Writer temporaneo (stdout silenziato); ritorna il testo.

    F3: il default di `config.REPORT_LANGUAGE` è `en`; i test di questa suite
    verificano le etichette italiane, quindi la lingua è esplicita.
    """
    path = tmp_path / nome
    writer = report.Writer(str(path))
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            report.render(data, writer, lingua="it")
    finally:
        writer.close()
    return path.read_text(encoding="utf-8")


def _caso(vista, nome="JOSS", org="openjournals", repo="joss-reviews", num=11102,
          soglia="2026-08-07"):
    return report.SottomissioneCasoVista(nome, org, repo, num, soglia, vista)


def _sottomissione(esito, esito_commenti=None, commenti_letti=0, ultimi=(),
                   soglia_dt=None, nuovi=0, **kw):
    vista = SottomissioneVista(esito, **kw)
    vista.esito_commenti = esito_commenti
    vista.commenti_letti = commenti_letti
    vista.ultimi = list(ultimi)
    vista.soglia_dt = soglia_dt
    vista.nuovi = nuovi
    return vista


def _rc(nome, workflows):
    return SimpleNamespace(nome=nome, workflows=workflows)


def _wc(vista, runs):
    return SimpleNamespace(vista=vista, runs=runs)


def _runc(vista, jobs):
    return SimpleNamespace(vista=vista, jobs=jobs)


def _jc(vista, log):
    return SimpleNamespace(vista=vista, log=log)


# ---------------------------------------------------------------- Writer

def test_writer_video_e_file(tmp_path, capsys):
    path = tmp_path / "out.txt"
    w = report.Writer(str(path))
    assert w.path == str(path)
    w.p("prima riga")
    w.p()
    w.p(123)
    w.close()
    out = capsys.readouterr().out
    assert out == "prima riga\n\n123\n"
    assert path.read_text(encoding="utf-8") == out
    assert w.f.closed is True


def test_writer_encoding_utf8(tmp_path):
    path = tmp_path / "out.txt"
    testo = "emoji 👋 accenti àèìòù greco αβγ cinese 中文"
    w = report.Writer(str(path))
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            w.p(testo)
    finally:
        w.close()
    assert path.read_text(encoding="utf-8") == testo + "\n"
    assert testo.encode("utf-8") in path.read_bytes()
    assert w.f.closed is True


def test_memory_writer_equivalente_al_writer(tmp_path):
    data = _data_minima(avvio=datetime.datetime(2026, 9, 17, 12, 0, 0),
                        token_caratteri=40, notif_token_caratteri=None,
                        client_usato="requests")
    path = tmp_path / "report.txt"
    memory = report.MemoryWriter(path=str(path))
    report.render(data, memory, lingua="it")
    memory.close()
    writer = report.Writer(str(path))
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            report.render(data, writer, lingua="it")
    finally:
        writer.close()
    assert memory.testo() == path.read_text(encoding="utf-8")


# ---------------------------------------------------------------- formattatori

@pytest.mark.parametrize("valore,atteso", [
    (None, "-"),
    ("", "-"),
    (0, "-"),
    ("2026-09-16T10:00:00Z", "2026-09-16 10:00 UTC"),
    ("2026-09-16T23:59:59Z", "2026-09-16 23:59 UTC"),
    ("2026-09-16T10:00:00+02:00", "2026-09-16 10:00 UTC"),
    ("2026-09-16", "2026-09-16 00:00 UTC"),
    ("non-una-data", "non-una-data"),
    (123, "123"),
])
def test_fmt_date(valore, atteso):
    assert report.fmt_date(valore) == atteso


@pytest.mark.parametrize("valore,atteso", [
    (None, "-"),
    ("", "-"),
    ("2026-08-14T10:00:00Z", "2026-08-14"),
    ("2026-08-14", "2026-08-14"),
    ("abc", "abc"),
    ("1234567890123", "1234567890"),
    (123, "123"),
])
def test_data_solo(valore, atteso):
    assert report.data_solo(valore) == atteso


@pytest.mark.parametrize("valore,atteso", [
    (None, "n/d"),
    (0, "0 min"),
    (59, "1 min"),
    (5340, "89 min"),
    (5399, "90 min"),
    (3600, "60 min"),
    (5400, "1.5 h"),
    (169200, "47.0 h"),
    (172799, "48.0 h"),
    (86400, "24.0 h"),
    (172800, "2.0 giorni"),
    (259200, "3.0 giorni"),
])
def test_fmt_durata(valore, atteso):
    assert report.fmt_durata(valore) == atteso


# ---------------------------------------------------------------- render: struttura

def test_render_ordine_sezioni_e_chiusura(tmp_path):
    testo = _render_testo(_data_minima(), tmp_path)
    posizioni = [testo.find(t) for t in TITOLI]
    assert all(p >= 0 for p in posizioni), posizioni
    assert posizioni == sorted(posizioni)
    assert testo.startswith("CHECK GITHUB — report di sola lettura (N47Lens)\n")
    righe = testo.splitlines()
    assert righe[-1] == "Copia del report salvata in: %s" % (tmp_path / "report.txt")
    assert righe[-2].startswith("Chiamate HTTP totali: 0")
    assert righe[-3].startswith("Rate limit GitHub (ultima chiamata): ? residui su ?")
    assert righe[-4] == ""


def test_render_intestazione(tmp_path):
    data = _data_minima(avvio=datetime.datetime(2026, 9, 17, 12, 0, 0),
                        token_caratteri=40, notif_token_caratteri=None,
                        client_usato="requests")
    righe = _render_testo(data, tmp_path).splitlines()
    assert righe[0] == "CHECK GITHUB — report di sola lettura (N47Lens)"
    assert righe[1] == "Data esecuzione: 2026-09-17 12:00 (locale)"
    assert righe[2] == ("Client HTTP: requests | Pausa tra chiamate: %.1fs | "
                        "Timeout: %ds | Retry: singolo su 429/5xx"
                        % (config.SLEEP, config.TIMEOUT_SEC))
    assert righe[3] == ("Token: GITHUB_TOKEN presente (40 caratteri), "
                        "GH_NOTIF_TOKEN ASSENTE. (valori mai stampati)")
    data2 = _data_minima(notif_token_caratteri=15)
    assert "GH_NOTIF_TOKEN presente (15 caratteri)" in _render_testo(data2, tmp_path)


def test_render_chiusura_contatori(tmp_path):
    cont = core.Contatori()
    cont.chiamate = 7
    cont.rate_remaining = "55"
    cont.rate_limit = "60"
    righe = _render_testo(_data_minima(contatori=cont), tmp_path).splitlines()
    assert righe[-3] == "Rate limit GitHub (ultima chiamata): 55 residui su 60"
    assert righe[-2] == "Chiamate HTTP totali: 7 (incluse le ripetizioni da retry)"
    assert righe[-1] == "Copia del report salvata in: %s" % (tmp_path / "report.txt")


def test_render_sintesi_statistiche_e_azioni(tmp_path):
    data = _data_minima(
        statistiche={"stelle": 10, "fork": 2, "download": 5, "issue_aperte": 3,
                     "pr_aperte": 1, "notifiche_totali": 4, "notifiche_unread": 2},
        esito_notifiche="OK", azioni=["prima azione", "seconda azione"])
    testo = _render_testo(data, tmp_path)
    assert "   Stelle totali (0 repo): 10" in testo
    assert "   Fork totali: 2" in testo
    assert "   Download totali release: 5" in testo
    assert "   Issue aperte: 3 | PR aperte: 1" in testo
    assert "   Notifiche: 4 totali, 2 non lette (accesso: OK)" in testo
    assert "   - SI: prima azione\n   - SI: seconda azione" in testo


def test_render_sintesi_zeri_e_nessuna_azione(tmp_path):
    testo = _render_testo(_data_minima(), tmp_path)
    assert "   Stelle totali (0 repo): 0" in testo
    assert "   Notifiche: 0 totali, 0 non lette (accesso: n/d)" in testo
    assert "   - NO: nessuna azione richiesta." in testo


# ---------------------------------------------------------------- render: A

def test_render_sezione_a_repo_ok(tmp_path):
    repo = report.RepoTrafficoVista(
        "N47Lab",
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
                    messaggio="Fix bug"),
    )
    testo = _render_testo(_data_minima(repos=[repo]), tmp_path)
    assert "-- N47Lab --" in testo
    assert "   Stelle: 7 | Fork: 2 | Watchers: 3" in testo
    assert ("   Ultimo push: 2026-09-16 08:00 UTC | Creato: 2026-01-15 | "
            "Visibilita: public | Archiviato: no") in testo
    assert "   Issue aperte: 2 | PR aperte: 1 (parziale, oltre 100)" in testo
    assert "   Release: 1" in testo
    assert "      - tag v1.0.0 (2026-08-01): 2 asset, 8 download" in testo
    assert "   Download totali release: 8" in testo
    assert "   Views 14gg: 120 totali / 45 unici" in testo
    assert "   Clones 14gg: 10 totali / 5 unici" in testo
    assert "   Ultimo commit: 2026-09-15 19:42 UTC | Fix bug" in testo


def test_render_sezione_a_errori_e_release_nessuna(tmp_path):
    errore = report.RepoTrafficoVista(
        "X",
        RepoVista(core.Esito(500, {"message": "boom"})),
        IssueAperteVista(core.Esito(500, {"message": "boom"})),
        ReleaseVista(core.Esito(500, {"message": "boom"})),
        TrafficoVista(core.Esito(500, {"message": "boom"})),
        TrafficoVista(core.Esito(500, {"message": "boom"})),
        CommitVista(core.Esito(500, {"message": "boom"})),
    )
    vuoto = report.RepoTrafficoVista(
        "Y",
        RepoVista(core.Esito(200, {}), stelle=0, fork=0, watchers=0, push=None,
                  creato=None, visibilita="private", archiviato=True),
        IssueAperteVista(core.Esito(200, [])),
        ReleaseVista(core.Esito(200, [])),
        TrafficoVista(core.Esito(200, {}), totali=0, unici=0),
        TrafficoVista(core.Esito(200, {}), totali=0, unici=0),
        CommitVista(core.Esito(200, [])),
    )
    parziale = report.RepoTrafficoVista(
        "Z",
        RepoVista(core.Esito(200, {"stargazers_count": 1})),
        IssueAperteVista(core.Esito(500, {"message": "boom"})),
        ReleaseVista(core.Esito(500, {"message": "boom"})),
        TrafficoVista(core.Esito(500, {"message": "boom"})),
        TrafficoVista(core.Esito(500, {"message": "boom"})),
        CommitVista(core.Esito(500, {"message": "boom"})),
    )
    testo = _render_testo(_data_minima(repos=[errore, vuoto, parziale]), tmp_path)
    assert "   ERRORE: repo non leggibile (HTTP 500): boom" in testo
    assert "   Issue/PR: non leggibili (HTTP 500): boom" in testo
    assert "   Release: non leggibili (HTTP 500): boom" in testo
    assert "   Views 14gg: non accessibili (HTTP 500): boom" in testo
    assert "   Clones 14gg: non accessibili (HTTP 500): boom" in testo
    assert "   Ultimo commit: non leggibile (HTTP 500)" in testo
    assert "   Release: nessuna" in testo
    assert "| Archiviato: si" in testo
    assert "   Ultimo commit: non leggibile (HTTP 200)" in testo


# ---------------------------------------------------------------- render: B

def test_render_sezione_b_issue_errore(tmp_path):
    caso = _caso(SottomissioneVista(core.Esito(404, {"message": "Not Found"})))
    testo = _render_testo(_data_minima(sottomissioni=[caso]), tmp_path)
    assert "-- JOSS: openjournals/joss-reviews#11102 (commenti nuovi dopo il 2026-08-07) --" in testo
    assert "   ERRORE: issue non leggibile (HTTP 404): Not Found" in testo


def test_render_sezione_b_commenti_vuoti(tmp_path):
    vista = _sottomissione(core.Esito(200, {}), core.Esito(200, []),
                           titolo="T", stato="open", label=[],
                           creato="2026-08-07T00:00:00Z",
                           aggiornato="2026-08-08T00:00:00Z", commenti=0,
                           soglia_dt="2026-08-08T00:00:00+00:00")
    testo = _render_testo(_data_minima(sottomissioni=[_caso(vista)]), tmp_path)
    assert "   Stato: open | Label: nessuna" in testo
    assert "   Commenti: nessuno" in testo
    assert ("   Commenti con data dal 2026-08-08 in poi (cioe' dopo il 2026-08-07): 0"
            in testo)


def test_render_sezione_b_commenti_errore(tmp_path):
    vista = _sottomissione(core.Esito(200, {}), core.Esito(403, {"message": "Forbidden"}),
                           titolo="T", stato="open", label=["a"], commenti=4)
    testo = _render_testo(_data_minima(sottomissioni=[_caso(vista)]), tmp_path)
    assert "   Commenti non leggibili (HTTP 403): Forbidden" in testo


def test_render_sezione_b_commenti_nuovi(tmp_path):
    vista = _sottomissione(
        core.Esito(200, {}), core.Esito(200, []), commenti_letti=2, nuovi=2,
        titolo="T", stato="open", label=["l1"],
        ultimi=[("2026-08-12T15:30:00Z", "referee", "ultimo", True),
                ("2026-08-10T12:00:00Z", "Strugiss", "penultimo", True)],
        soglia_dt="2026-08-08T00:00:00+00:00")
    testo = _render_testo(_data_minima(sottomissioni=[_caso(vista)]), tmp_path)
    assert "   Ultimi 3 commenti (dal piu recente, su 2 totali):" in testo
    assert "      - 2026-08-12 15:30 UTC | referee | ultimo  [NUOVO]" in testo
    assert "   Commento piu recente: referee il 2026-08-12 15:30 UTC" in testo
    assert ("   Commenti con data dal 2026-08-08 in poi (cioe' dopo il 2026-08-07): 2"
            in testo)


# ---------------------------------------------------------------- render: C

def test_render_sezione_c_errori_e_vuota(tmp_path):
    ko = MenzioniVista(termine="Strugiss", ok_ricerca=False,
                       errori=[("is:issue", core.Esito(403, {"message": "Forbidden"})),
                               ("is:pull-request", core.Esito(429, {"message": "rate limit"}))])
    vuota = MenzioniVista(termine="N47Lab", ok_ricerca=True, totale=0, esterni_count=0)
    testo = _render_testo(_data_minima(menzioni=[ko, vuota]), tmp_path)
    assert "   Ricerca 'is:issue' non riuscita (HTTP 403): Forbidden" in testo
    assert "   Ricerca 'is:pull-request' non riuscita (HTTP 429): rate limit" in testo
    assert "   Risultati totali (issue+PR): 0 | esterni ai repo Strugiss: 0" in testo
    assert "   Nessun risultato esterno." in testo


def test_render_sezione_c_voci_e_altri(tmp_path):
    vista = MenzioniVista(
        termine="Strugiss", ok_ricerca=True, totale=5, esterni_count=3,
        voci=[("esterno/repo", "Issue", 5, "titolo", "open", "2026-09-01T10:00:00Z")],
        altri=2)
    testo = _render_testo(_data_minima(menzioni=[vista]), tmp_path)
    assert ("      - [esterno/repo] Issue #5: titolo | stato=open | agg. 2026-09-01"
            in testo)
    assert "      ... e altri 2 risultati esterni" in testo


# ---------------------------------------------------------------- render: D

def test_render_sezione_d_rami(tmp_path):
    wf_ok = WorkflowVista(core.Esito(200, {}), "CI", ".github/workflows/ci.yml",
                          "active", 99)
    wf_dis = WorkflowVista(core.Esito(200, {}), "Docs", ".github/workflows/docs.yml",
                           "disabled_manually", 100)
    run_ok = RunVista(core.Esito(200, {}), 10, "CI", "main", "success",
                      "2026-09-10T10:00:00Z", 501)
    run_ko = RunVista(core.Esito(200, {}), 42, "CI", "main", "failure",
                      "2026-09-16T10:00:00Z", 9001)
    job_ok = JobFallitoVista(core.Esito(200, {}), "pytest", "Run pytest", 7001)
    job_senza_log = JobFallitoVista(core.Esito(200, {}), "docs", "-", 7002)
    job_log_errore = JobFallitoVista(core.Esito(200, {}), "lint", "ruff", 7003)
    repo1 = _rc("N47Lab", [
        _wc(wf_ok, [_runc(run_ok, []),
                    _runc(run_ko, [_jc(job_ok, core.Esito(200, LOG)),
                                   _jc(job_senza_log, None)])]),
        _wc(wf_dis, []),
    ])
    repo2 = _rc("Altro", [
        _wc(wf_ok, [_runc(run_ko, [_jc(job_log_errore, core.Esito(500, {"message": "boom"}))])])])
    repo3 = _rc("SenzaActions", [_wc(WorkflowVista(core.Esito(404, {"message": "Not Found"})), [])])
    repo4 = _rc("ErroreWf", [_wc(WorkflowVista(core.Esito(500, {"message": "boom"})), [])])
    repo5 = _rc("SenzaWf", [])
    repo6 = _rc("RunKo", [_wc(wf_ok, [_runc(RunVista(core.Esito(403, {"message": "Forbidden"})), [])])])
    repo7 = _rc("SenzaJob", [_wc(wf_ok, [_runc(run_ko, [])])])
    repo8 = _rc("JobKo", [_wc(wf_ok, [_runc(run_ko, [_jc(JobFallitoVista(core.Esito(500, {"message": "boom"})), None)])])])

    testo = _render_testo(_data_minima(ci=[repo1, repo2, repo3, repo4, repo5, repo6,
                                           repo7, repo8]), tmp_path)
    assert "   Workflow: CI (.github/workflows/ci.yml)" in testo
    assert "   Workflow: Docs (.github/workflows/docs.yml) [stato: disabled_manually]" in testo
    assert "      - run #10 | CI | branch main | success | 2026-09-10 10:00 UTC" in testo
    assert "      - run #42 | CI | branch main | failure | 2026-09-16 10:00 UTC" in testo
    assert "        job fallito: pytest | step: Run pytest" in testo
    assert "        primo errore: test_x fallito" in testo
    assert "        log non scaricato (limite %d raggiunto)" % config.MAX_LOG in testo
    assert "        log non disponibile (HTTP 500): boom" in testo
    assert "   Nessun workflow." in testo
    assert "   Nessuna Actions/workflow (HTTP 404 - forse repo senza Actions o senza accesso)." in testo
    assert "   Workflow non leggibili (HTTP 500): boom" in testo
    assert "      Nessun run." in testo
    assert "      Run non leggibili (HTTP 403): Forbidden" in testo
    assert "        nessun job marcato failure nei dettagli" in testo
    assert "        jobs non leggibili (HTTP 500): boom" in testo


def test_render_sezione_d_ci_none(tmp_path):
    testo = _render_testo(_data_minima(ci=None), tmp_path)
    assert "D) CI / ACTIONS (ultimi 2 run per ogni workflow)" in testo
    assert "Nessun workflow." not in testo


# ---------------------------------------------------------------- render: E

def test_render_sezione_e_token_assente(tmp_path):
    vista = NotificheVista(esito=None, esito_accesso="assente")
    testo = _render_testo(_data_minima(notifiche=vista), tmp_path)
    assert "   GH_NOTIF_TOKEN ASSENTE nel file .env -> sezione non eseguibile." in testo


def test_render_sezione_e_vista_none(tmp_path):
    testo = _render_testo(_data_minima(), tmp_path)
    assert "E) NOTIFICHE (token GH_NOTIF_TOKEN)" in testo
    assert "ASSENTE nel file" not in testo
    assert "NOTIFICHE: " not in testo


def test_render_sezione_e_risposta_inattesa(tmp_path):
    vista = NotificheVista(esito=core.Esito(200, {"message": "non lista"}),
                           esito_accesso="risposta inattesa")
    testo = _render_testo(_data_minima(notifiche=vista), tmp_path)
    assert "   NOTIFICHE: risposta inattesa dal server." in testo


@pytest.mark.parametrize("status", [401, 403])
def test_render_sezione_e_non_accessibile(status, tmp_path):
    vista = NotificheVista(esito=core.Esito(status, {"message": "no"}),
                           esito_accesso="HTTP %d" % status)
    testo = _render_testo(_data_minima(notifiche=vista), tmp_path)
    assert "   NOTIFICHE: non accessibile (HTTP %d): no" % status in testo
    assert "   Il token esiste ma non ha permesso 'Notifications' (o e' scaduto)." in testo


def test_render_sezione_e_errore_generico(tmp_path):
    vista = NotificheVista(esito=core.Esito(429, {"message": "rate limit"}),
                           esito_accesso="HTTP 429")
    testo = _render_testo(_data_minima(notifiche=vista), tmp_path)
    assert "   NOTIFICHE: errore (HTTP 429): rate limit" in testo


def test_render_sezione_e_ok_con_voci(tmp_path):
    vista = NotificheVista(
        esito=core.Esito(200, []), esito_accesso="OK", totale=2, non_lette=1,
        voci=[("NUOVA", "Issue", "Titolo", "esterno/repo", "2026-09-14T00:00:00Z")])
    testo = _render_testo(_data_minima(notifiche=vista), tmp_path)
    assert "   Accesso OK (HTTP 200). Notifiche restituite: 2" in testo
    assert "   - [NUOVA] Issue | Titolo | esterno/repo | 2026-09-14 00:00 UTC" in testo
    assert "   Non lette: 1 / 2" in testo


def test_render_sezione_e_ok_vuote(tmp_path):
    vista = NotificheVista(esito=core.Esito(200, []), esito_accesso="OK")
    testo = _render_testo(_data_minima(notifiche=vista), tmp_path)
    assert "   Accesso OK (HTTP 200). Notifiche restituite: 0" in testo
    assert "   Non lette:" not in testo


# ---------------------------------------------------------------- render: G

def test_render_sezione_g(tmp_path):
    vista_ok = ZenodoVista(core.Esito(200, {}), titolo="Titolo", pubblicazione="2026-08-14",
                           versione="v1", views=10, uniche=5, download=3, unici=2)
    zen = ZenodoReportVista(viste=[vista_ok] * 7, tot_download=21, tot_views=70,
                            tot_uniche=35)
    testo = _render_testo(_data_minima(zenodo=zen), tmp_path)
    assert "-- PRL preprint (zenodo.21938548) --" in testo
    assert "   Titolo: Titolo" in testo
    assert "   Pubblicato: 2026-08-14 | Versione: v1 | DOI: 10.5281/zenodo.21938548" in testo
    assert "   Views: 10 (5 uniche) | Download: 3 (2 unici)" in testo
    assert "   TOTALE Zenodo (8 record): 21 download complessivi | 70 views (35 uniche)" in testo


def test_render_sezione_g_errore_e_none(tmp_path):
    zen = ZenodoReportVista(viste=[ZenodoVista(core.Esito(500, {"message": "boom"}))])
    testo = _render_testo(_data_minima(zenodo=zen), tmp_path)
    assert "   ERRORE (HTTP 500): boom" in testo
    testo2 = _render_testo(_data_minima(zenodo=None), tmp_path)
    assert "   Dati non raccolti (raccolta non eseguita)." in testo2


# ---------------------------------------------------------------- render: H

def test_render_sezione_h_ok(tmp_path):
    data = _data_minima(
        pypi_recenti=PypiRecentVista(core.Esito(200, {}), last_day=1, last_week=7,
                                     last_month=30),
        pypi_complessivo=PypiOverallVista(core.Esito(200, {}), totale=123,
                                          date_min="2026-08-01", date_max="2026-09-01"),
        pypi_meta=PypiMetaVista(core.Esito(200, {}), versione="0.2.3",
                                requires_python=">=3.9",
                                upload="2026-08-10T00:00:00Z"))
    testo = _render_testo(data, tmp_path)
    assert "H) PYPI (pacchetto %s)" % config.PYPI_PACKAGE in testo
    assert "   Download recenti: ultimo giorno 1 | ultima settimana 7 | ultimo mese 30" in testo
    assert "   Totale complessivo (senza mirror): 123 download (dal 2026-08-01 al 2026-09-01)" in testo
    assert "   Versione attuale: 0.2.3 | requires_python: >=3.9 | upload: 2026-08-10" in testo


def test_render_sezione_h_retry_e_none(tmp_path):
    data = _data_minima(
        pypi_recenti=PypiRecentVista(core.Esito(429, {"message": "rate"}), retry_avvenuto=True),
        pypi_complessivo=PypiOverallVista(core.Esito(429, {"message": "rate"}),
                                          retry_avvenuto=True))
    testo = _render_testo(data, tmp_path)
    assert ("   Statistiche 'recent' non disponibile (HTTP 429): 1 retry dopo %d secondi..."
            % config.RETRY_PYPI_SEC) in testo
    assert "   Download recenti: rate-limited, riprovare dopo (HTTP 429)" in testo
    assert ("   Totale complessivo non disponibile (HTTP 429): 1 retry dopo %d secondi..."
            % config.RETRY_PYPI_SEC) in testo
    assert "   Totale complessivo: rate-limited, riprovare dopo (HTTP 429)" in testo
    assert "   Versione attuale: non raccolta (raccolta non eseguita)." in testo
    testo2 = _render_testo(_data_minima(), tmp_path)
    assert "   Download recenti: non raccolti (raccolta non eseguita)." in testo2
    assert "   Totale complessivo: non raccolto (raccolta non eseguita)." in testo2


def test_render_sezione_h_senza_pacchetti(tmp_path):
    data = _data_minima(pypi=[])
    testo = _render_testo(data, tmp_path)
    assert "H) PYPI (pacchetto n/d)" in testo
    assert "   Nessun pacchetto PyPI configurato." in testo
    assert "Download recenti" not in testo
    assert "Totale complessivo" not in testo


# ---------------------------------------------------------------- render: I

def test_render_sezione_i_ok(tmp_path):
    oa = OpenAlexVista(
        autore=AutoreVista(core.Esito(200, {}), nome="N47", lavori=5, citazioni=9,
                           trovato=True),
        voci=[("10.5281/zenodo.1", "PRL", LavoroVista(core.Esito(200, {}),
                                                     doi="10.5281/zenodo.1",
                                                     titolo="Titolo", anno=2026,
                                                     citazioni=3, trovato=True)),
              ("10.5281/zenodo.2", "altro", None),
              ("10.5281/zenodo.3", "terzo", LavoroVista(core.Esito(500, {"message": "boom"}),
                                                        doi="10.5281/zenodo.3"))],
        trovati=1, citazioni_totali=3)
    testo = _render_testo(_data_minima(openalex=oa), tmp_path)
    assert "   Autore (ORCID %s): N47" % config.ORCID in testo
    assert "   Lavori: 5 | Citazioni totali: 9" in testo
    assert "      - 10.5281/zenodo.1 (PRL): Titolo | anno 2026 | citazioni 3" in testo
    assert "      - 10.5281/zenodo.2 (altro): non ancora indicizzato" in testo
    assert "      - 10.5281/zenodo.3 (terzo): errore (HTTP 500): boom" in testo
    assert "   Record indicizzati: 1 su 8 | citazioni complessive: 3" in testo


def test_render_sezione_i_autore_assente_e_none(tmp_path):
    oa = OpenAlexVista(autore=AutoreVista(core.Esito(200, {}), trovato=False))
    testo = _render_testo(_data_minima(openalex=oa), tmp_path)
    assert "   Autore ORCID %s: nessun profilo OpenAlex trovato" % config.ORCID in testo
    oa2 = OpenAlexVista(autore=AutoreVista(core.Esito(500, {"message": "boom"})))
    assert "   Autore: non disponibile (HTTP 500): boom" in _render_testo(
        _data_minima(openalex=oa2), tmp_path)
    assert "   Dati non raccolti (raccolta non eseguita)." in _render_testo(
        _data_minima(openalex=None), tmp_path)


# ---------------------------------------------------------------- render: J

def test_render_sezione_j_ok(tmp_path):
    vista = ChaossVista(
        esito=core.Esito(200, {}),
        bus_factor=BusFactorVista(n=3, top_login="Strugiss", top_commit=50,
                                  top_quota=50.0),
        frequenza=FrequenzaVista(n=3, media_sec=108000.0, min_sec=43200.0,
                                 max_sec=172800.0),
        esito_issue=core.Esito(200, [{"number": 1}]),
        totali=10, chiuse=5, closure_ratio=50.0, campione=10,
        tempo_mediano_sec=216000.0, senza_risposta=2,
        prima_num=1, prima_data="2026-08-01T00:00:00Z", prima_titolo="Prima",
        prima_tempo_sec=172800.0)
    testo = _render_testo(_data_minima(chaoss=[("N47Lab", vista)]), tmp_path)
    assert "-- N47Lab --" in testo
    assert "   Bus factor grezzo: 3 contributor | top: Strugiss (50 commit, 50.0% del totale)" in testo
    assert "   Frequenza release: 3 release | intervallo medio 1.2 giorni (min 0.5, max 2.0)" in testo
    assert "   Issue: 10 totali (5 chiuse, closure ratio 50%)" in testo
    assert "   Tempo mediano prima risposta (campione 10 issue): 2.5 giorni" in testo
    assert "   Issue senza risposta nel campione: 2 su 10" in testo
    assert "   Prima issue (piu vecchia): #1 del 2026-08-01 'Prima' -> prima risposta in 2.0 giorni" in testo


def test_render_sezione_j_vuota_e_errore(tmp_path):
    vuota = ChaossVista()
    errore = ChaossVista(esito=core.Esito(500, {"message": "boom"}),
                         esito_issue=core.Esito(500, {"message": "boom"}))
    testo = _render_testo(_data_minima(chaoss=[("A", vuota), ("B", errore)]), tmp_path)
    assert "   Bus factor: n/d (nessun contributor)" in testo
    assert "   Frequenza release: n/d (0 release)" in testo
    assert "   Issue: non leggibili (HTTP -1)" in testo
    assert "   Bus factor: non leggibile (HTTP 500): boom" in testo
    assert "   Issue: non leggibili (HTTP 500): boom" in testo
    assert "   Dati non raccolti (raccolta non eseguita)." in _render_testo(
        _data_minima(chaoss=None), tmp_path)


# ---------------------------------------------------------------- render: K

def _hn_pieno():
    return HnReportVista(
        viste=[
            HnVista("N47Lab", core.Esito(200, {}), nb_hits=4, rilevanti=2,
                    voci=[HnHitVista(objectID="1", titolo="Post top",
                                     created_at="2026-09-16T10:00:00Z",
                                     punti=5, commenti=2),
                          HnHitVista(objectID="2", titolo="Secondo")]),
            HnVista("TRILogos", core.Esito(200, {}), nb_hits=0, rilevanti=0),
        ],
        url_vista=HnVista("github.com/Strugiss", core.Esito(200, {}),
                          nb_hits=1, rilevanti=1,
                          voci=[HnHitVista(objectID="3", titolo="Repo ok",
                                           created_at="2026-09-15T10:00:00Z",
                                           punti=1, commenti=0)]),
        rilevanti_totali=3, dedup_totali=3)


def _eco_pieno():
    return EcosystemsReportVista(
        repos=[("N47Lab", EcoRepoVista(core.Esito(200, {}), stelle=7, fork=2,
                                       issue_aperte=1, licenza="MIT",
                                       sincronizzato="2026-09-16T08:00:00Z"))],
        pacchetto=EcoPacchettoVista(core.Esito(200, {}), nome="research-timeline",
                                    versioni=5, ultima_versione="0.2.3",
                                    ultima_data="2026-08-10T00:00:00Z",
                                    dipendenti_pacchetti=2, dipendenti_repo=3))


def _archive_pieno():
    return ArchiveReportVista(
        viste=[ArchiveQueryVista("DOI PRL", '"10.5281/zenodo.21938548"',
                                 core.Esito(200, {}), num_found=4,
                                 items=[ArchiveItemVista(identifier="a", titolo="Titolo",
                                                         data="2026-01-02"),
                                        ArchiveItemVista(identifier="b", titolo="Secondo doc",
                                                         data="2026-01-01")])],
        tot_found=4, tot_items=2)


def _data_a_j_ricca(**kw):
    """ReportData con A-J rappresentative (per il test di invarianza con K)."""
    repo = report.RepoTrafficoVista(
        "N47Lab",
        RepoVista(core.Esito(200, {}), stelle=7, fork=2, watchers=3),
        IssueAperteVista(core.Esito(200, []), n_issue=2, n_pr=1),
        ReleaseVista(core.Esito(200, []),
                     voci=[("v1.0.0", "2026-08-01T12:00:00Z", 2, 8)],
                     download_totali=8),
        TrafficoVista(core.Esito(200, {}), totali=120, unici=45),
        TrafficoVista(core.Esito(200, {}), totali=10, unici=5),
        CommitVista(core.Esito(200, [{}]), data="2026-09-15T19:42:00Z",
                    messaggio="Fix bug"))
    caso = _caso(_sottomissione(core.Esito(200, {}), core.Esito(200, []), titolo="T",
                                stato="open", label=[], commenti=0,
                                soglia_dt="2026-08-08T00:00:00+00:00"))
    base = dict(
        repos=[repo], sottomissioni=[caso],
        menzioni=[MenzioniVista(termine="Strugiss", ok_ricerca=True, totale=5,
                                esterni_count=0)],
        ci=[_rc("N47Lab", [_wc(WorkflowVista(core.Esito(200, {}), "CI", ".yml",
                                             "active", 99),
                               [_runc(RunVista(core.Esito(200, {}), 10, "CI", "main",
                                               "success", "2026-09-10T10:00:00Z", 501),
                                      [])])])],
        notifiche=NotificheVista(core.Esito(200, []), esito_accesso="OK"),
        statistiche={"stelle": 7, "fork": 2, "download": 8, "issue_aperte": 2,
                     "pr_aperte": 1, "notifiche_totali": 0, "notifiche_unread": 0},
        esito_notifiche="OK", azioni=["nessuna"],
        zenodo=ZenodoReportVista(viste=[ZenodoVista(core.Esito(200, {}), titolo="T")]),
        pypi_recenti=PypiRecentVista(core.Esito(200, {}), last_day=1, last_week=2,
                                     last_month=3),
        pypi_complessivo=PypiOverallVista(core.Esito(200, {}), totale=123),
        pypi_meta=PypiMetaVista(core.Esito(200, {}), versione="0.2.3"),
        openalex=OpenAlexVista(autore=AutoreVista(core.Esito(200, {}), trovato=False)),
        chaoss=[("N47Lab", ChaossVista())],
    )
    base.update(kw)
    return _data_minima(**base)


def test_render_sezione_k_ordine_e_sotto_blocchi(tmp_path):
    testo = _render_testo(_data_minima(hn=_hn_pieno(), ecosystems=_eco_pieno(),
                                       archive=_archive_pieno()), tmp_path)
    righe = testo.splitlines()
    pos_j = next(i for i, r in enumerate(righe) if r.startswith("J) CHAOSS-LITE"))
    pos_k = next(i for i, r in enumerate(righe) if r.startswith("K) MENZIONI ESTERNE"))
    pos_chiusura = next(i for i, r in enumerate(righe) if r.startswith("Rate limit GitHub"))
    assert pos_j < pos_k < pos_chiusura
    assert righe[pos_k - 1] == "=" * 78
    assert righe[pos_k - 2] == ""
    pos_hn = next(i for i, r in enumerate(righe) if r == "-- Hacker News (hn.algolia.com) --")
    pos_eco = next(i for i, r in enumerate(righe)
                   if r == "-- Ecosyste.ms (repos.ecosyste.ms, packages.ecosyste.ms) --")
    pos_ia = next(i for i, r in enumerate(righe) if r == "-- Internet Archive (archive.org) --")
    assert pos_k < pos_hn < pos_eco < pos_ia < pos_chiusura


def test_render_sezione_k_none(tmp_path):
    testo = _render_testo(_data_minima(hn=None, ecosystems=None, archive=None), tmp_path)
    assert "K) MENZIONI ESTERNE (Hacker News, Ecosyste.ms, Internet Archive)" in testo
    assert testo.count("   Non raccolto (raccolta non eseguita).") == 3
    assert "-- Hacker News (hn.algolia.com) --" in testo
    assert "-- Ecosyste.ms (repos.ecosyste.ms, packages.ecosyste.ms) --" in testo
    assert "-- Internet Archive (archive.org) --" in testo


def test_render_sezione_k_errori(tmp_path):
    hn = HnReportVista(
        viste=[HnVista("N47Lab", core.Esito(429, {"message": "rate limit"})),
               HnVista("TRILogos", core.Esito(200, {}), nb_hits=None, rilevanti=0)],
        url_vista=HnVista("github.com/Strugiss", core.Esito(500, {"message": "boom"})))
    eco = EcosystemsReportVista(
        repos=[("N47Lab", EcoRepoVista(core.Esito(404, {"message": "Not Found"}))),
               ("TRILogos", EcoRepoVista(core.Esito(500, {"message": "boom"}))),
               ("SenzaVista", None)],
        pacchetto=EcoPacchettoVista(core.Esito(500, {"message": "boom"})))
    arch = ArchiveReportVista(
        viste=[ArchiveQueryVista("DOI PRL", '"x"', core.Esito(503, {"message": "unavailable"})),
               ArchiveQueryVista("Vuota", '"y"', core.Esito(200, {}), num_found=0,
                                 items=[])])
    testo = _render_testo(_data_minima(hn=hn, ecosystems=eco, archive=arch), tmp_path)
    assert '   Ricerca "N47Lab" non riuscita (HTTP 429): rate limit' in testo
    assert '   Ricerca "TRILogos": risposta inattesa' in testo
    assert ("   Ricerca link ai repo (github.com/%s) non riuscita (HTTP 500): boom"
            % config.OWNER) in testo
    assert "   N47Lab: non indicizzato (HTTP 404)" in testo
    assert "   TRILogos: errore HTTP 500: boom" in testo
    assert "   SenzaVista: errore HTTP -1" in testo
    assert ("   Pacchetto %s (%s): errore HTTP 500: boom"
            % (config.PYPI_PACKAGE, config.ECOSYSTEMS_REGISTRY)) in testo
    assert "   DOI PRL: ricerca non riuscita (HTTP 503)" in testo
    assert "   Vuota: 0 item" in testo
    eco_senza = EcosystemsReportVista(repos=[], pacchetto=None)
    testo2 = _render_testo(_data_minima(ecosystems=eco_senza), tmp_path)
    assert ("   Pacchetto %s (%s): errore HTTP -1"
            % (config.PYPI_PACKAGE, config.ECOSYSTEMS_REGISTRY)) in testo2


def test_render_sezione_k_pacchetto_non_configurato(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "PYPI_PACKAGE", "")
    eco = EcosystemsReportVista(repos=[], pacchetto=None)
    testo = _render_testo(_data_minima(ecosystems=eco), tmp_path)
    assert "   Pacchetto PyPI: non configurato." in testo
    assert "errore HTTP -1" not in testo


def test_render_sezione_k_archive_risposta_inattesa_e_coda_fulltext(tmp_path):
    arch = ArchiveReportVista(
        viste=[ArchiveQueryVista("DOI PRL", '"zenodo.21938548"', core.Esito(200, {}),
                                 num_found=None, items=[]),
               ArchiveQueryVista("Vuota", '"y"', core.Esito(200, {}), num_found=0,
                                 items=[])])
    testo = _render_testo(_data_minima(archive=arch), tmp_path)
    assert ("   DOI PRL: risposta inattesa (archivio non disponibile per la query)"
            in testo)
    assert "   Vuota: 0 item" in testo
    assert ("   Nota: i risultati Internet Archive sono match full-text (non esatto)."
            in testo)


def test_render_sezione_k_conteggi_e_top(tmp_path):
    testo = _render_testo(_data_minima(hn=_hn_pieno(), ecosystems=_eco_pieno(),
                                       archive=_archive_pieno()), tmp_path)
    assert ("   Ricerche: 3 (2 termini + link ai repo) | hit rilevanti (dedup): 3"
            in testo)
    assert ('   - "N47Lab": 2 hit | top: "Post top" (2026-09-16, 5 punti, 2 commenti)'
            in testo)
    assert '      top: "Secondo" (-, n/d punti, n/d commenti)' in testo
    assert '   - "TRILogos": 0 hit' in testo
    assert "   Link ai repo (github.com/%s): 1 hit" % config.OWNER in testo
    assert ("   N47Lab: 7 stelle | 2 fork | 1 issue | licenza MIT | sinc. 2026-09-16"
            in testo)
    assert ("   Pacchetto %s (%s): v0.2.3 del 2026-08-10 | 5 versioni | "
            "dipendenti: 2 pacchetti / 3 repo"
            % (config.PYPI_PACKAGE, config.ECOSYSTEMS_REGISTRY)) in testo
    assert '   DOI PRL: 4 item | top: "Titolo" (2026-01-02)' in testo
    assert '      top: "Secondo doc" (2026-01-01)' in testo


def test_render_sezione_k_non_cambia_a_j(tmp_path):
    avvio = datetime.datetime(2026, 9, 17, 12, 0, 0)
    testo_vuoto = _render_testo(_data_a_j_ricca(avvio=avvio), tmp_path)
    testo_pieno = _render_testo(_data_a_j_ricca(avvio=avvio, hn=_hn_pieno(),
                                                ecosystems=_eco_pieno(),
                                                archive=_archive_pieno()), tmp_path)
    inizio = "K) MENZIONI ESTERNE"
    fine = "Rate limit GitHub (ultima chiamata):"
    pre_vuoto, resto_vuoto = testo_vuoto.split(inizio, 1)
    pre_pieno, resto_pieno = testo_pieno.split(inizio, 1)
    assert pre_vuoto == pre_pieno
    k_vuoto = resto_vuoto.split(fine, 1)[0]
    k_pieno = resto_pieno.split(fine, 1)[0]
    assert k_vuoto != k_pieno
    assert "Non raccolto" in k_vuoto and "Non raccolto" not in k_pieno
    assert resto_vuoto.split(fine, 1)[1] == resto_pieno.split(fine, 1)[1]


# ---------------------------------------------------------------- robustezza

def test_render_viste_errore_senza_crash(tmp_path):
    """ReportData con A-J tutte in errore/None: render completa senza eccezioni."""
    repo_ko = report.RepoTrafficoVista(
        "X", RepoVista(core.Esito(500, {"message": "boom"})),
        IssueAperteVista(core.Esito(500, {"message": "boom"})),
        ReleaseVista(core.Esito(500, {"message": "boom"})),
        TrafficoVista(core.Esito(500, {"message": "boom"})),
        TrafficoVista(core.Esito(500, {"message": "boom"})),
        CommitVista(core.Esito(500, {"message": "boom"})))
    data = _data_minima(
        repos=[repo_ko],
        sottomissioni=[_caso(_sottomissione(core.Esito(500, {"message": "boom"})))],
        menzioni=[MenzioniVista(termine="X", ok_ricerca=False,
                                errori=[("is:issue", core.Esito(500, {"message": "boom"}))])],
        ci=[_rc("X", [_wc(WorkflowVista(core.Esito(500, {"message": "boom"})), [])])],
        notifiche=NotificheVista(esito=core.Esito(403, {"message": "no"}),
                                 esito_accesso="HTTP 403"),
        esito_notifiche="HTTP 403",
        zenodo=ZenodoReportVista(viste=[ZenodoVista(core.Esito(500, {"message": "boom"}))]),
        pypi_recenti=PypiRecentVista(core.Esito(429, {"message": "rate"}), retry_avvenuto=True),
        pypi_complessivo=PypiOverallVista(core.Esito(429, {"message": "rate"}), retry_avvenuto=True),
        pypi_meta=PypiMetaVista(core.Esito(404, {"message": "Not Found"})),
        openalex=OpenAlexVista(autore=AutoreVista(core.Esito(500, {"message": "boom"})),
                               voci=[("10.5281/zenodo.1", "x", None),
                                     ("10.5281/zenodo.2", "y", LavoroVista(core.Esito(500, {"message": "boom"}), doi="z"))]),
        chaoss=[("X", ChaossVista(esito=core.Esito(500, {"message": "boom"})))],
        statistiche=None, azioni=[], token_caratteri=None, notif_token_caratteri=None,
        client_usato=None, avvio=None, durata_sec=None, contatori=None)
    testo = _render_testo(data, tmp_path)
    for titolo in TITOLI:
        assert titolo in testo
    assert testo.rstrip().endswith("Copia del report salvata in: %s" % (tmp_path / "report.txt"))
