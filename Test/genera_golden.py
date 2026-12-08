# -*- coding: utf-8 -*-
"""F0 — generatore dei golden 0.1.0 (report testuale e HTML).

Costruisce una `ReportData` sintetica e deterministica e produce:
  Test/dati/golden_it_010.txt
  Test/dati/golden_it_010.html

I file sono prodotti dal codice 0.1.0 (non scritti a mano) e servono al test
`Test/test_report_golden.py` per verificare che la 0.2.0 cambi solo la riga
Zenodo (7 -> 8 record) e i campi normalizzati. Uso, dalla root del progetto:

    python Test/genera_golden.py

ZERO rete: solo dataclass, Esito finti e contatori in memoria.
"""

import datetime
import os
import sys
from types import SimpleNamespace

QUI = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(os.path.dirname(QUI), "Script")
if SCRIPT not in sys.path:
    sys.path.insert(0, SCRIPT)

from n47lens import core, report, report_html  # noqa: E402
from n47lens.archive_api import (ArchiveItemVista, ArchiveQueryVista,  # noqa: E402
                                 ArchiveReportVista)
from n47lens.ecosystems_api import (EcoPacchettoVista, EcoRepoVista,  # noqa: E402
                                    EcosystemsReportVista)
from n47lens.github_api import (BusFactorVista, ChaossVista, CommitVista,  # noqa: E402
                                FrequenzaVista, IssueAperteVista,
                                JobFallitoVista, MenzioniVista,
                                NotificheVista, ReleaseVista, RepoVista,
                                RunVista, SottomissioneVista, TrafficoVista,
                                WorkflowVista)
from n47lens.hn_api import HnHitVista, HnReportVista, HnVista  # noqa: E402
from n47lens.openalex_api import (AutoreVista, LavoroVista,  # noqa: E402
                                  OpenAlexVista)
from n47lens.pypi_api import (PypiMetaVista, PypiOverallVista,  # noqa: E402
                              PypiRecentVista)
from n47lens.zenodo_api import ZenodoReportVista, ZenodoVista  # noqa: E402

DATI = os.path.join(QUI, "dati")
GOLDEN_TXT = os.path.join(DATI, "golden_it_010.txt")
GOLDEN_HTML = os.path.join(DATI, "golden_it_010.html")
PERCORSO_REPORT = "Test/dati/golden_it_010.txt"
LOG = "setup ok\n##[error]test_x fallito\nfine\n"


class Buffer:
    """Writer in memoria con lo stesso contratto p()/path di report.Writer."""

    def __init__(self, path=PERCORSO_REPORT):
        self.path = path
        self.righe = []

    def p(self, s=""):
        self.righe.append(str(s))

    def close(self):
        pass

    def testo(self):
        return "".join(riga + "\n" for riga in self.righe)


def _rc(nome, workflows):
    return SimpleNamespace(nome=nome, workflows=workflows)


def _wc(vista, runs):
    return SimpleNamespace(vista=vista, runs=runs)


def _runc(vista, jobs):
    return SimpleNamespace(vista=vista, jobs=jobs)


def _jc(vista, log):
    return SimpleNamespace(vista=vista, log=log)


def _contatori():
    cont = core.Contatori()
    cont.chiamate = 123
    cont.rate_remaining = "4321"
    cont.rate_limit = "5000"
    return cont


def _repo_ok():
    return report.RepoTrafficoVista(
        "N47Lab",
        RepoVista(core.Esito(200, {}), stelle=7, fork=2, watchers=3,
                  push="2026-09-16T08:00:00Z", creato="2026-01-15T10:30:00Z",
                  visibilita="public", archiviato=False),
        IssueAperteVista(core.Esito(200, []), n_issue=2, n_pr=1, troncato=False),
        ReleaseVista(core.Esito(200, []),
                     voci=[("v1.0.0", "2026-08-01T12:00:00Z", 2, 8),
                           ("v0.9.0", "2026-07-01T12:00:00Z", 1, 3)],
                     download_totali=11,
                     date=["2026-08-01T12:00:00Z", "2026-07-01T12:00:00Z"]),
        TrafficoVista(core.Esito(200, {}), totali=120, unici=45),
        TrafficoVista(core.Esito(200, {}), totali=10, unici=5),
        CommitVista(core.Esito(200, [{}]), data="2026-09-15T19:42:00Z",
                    messaggio="Fix definitivo del renderer"),
    )


def _repo_errori():
    return report.RepoTrafficoVista(
        "TRILogos",
        RepoVista(core.Esito(500, {"message": "boom"})),
        IssueAperteVista(core.Esito(500, {"message": "boom"})),
        ReleaseVista(core.Esito(500, {"message": "boom"})),
        TrafficoVista(core.Esito(500, {"message": "boom"})),
        TrafficoVista(core.Esito(500, {"message": "boom"})),
        CommitVista(core.Esito(500, {"message": "boom"})),
    )


def _repo_vuoto():
    return report.RepoTrafficoVista(
        "research-timeline",
        RepoVista(core.Esito(200, {}), stelle=0, fork=0, watchers=0, push=None,
                  creato=None, visibilita="public", archiviato=True),
        IssueAperteVista(core.Esito(200, []), n_issue=0, n_pr=0, troncato=True),
        ReleaseVista(core.Esito(200, []), voci=[], download_totali=0),
        TrafficoVista(core.Esito(200, {}), totali=0, unici=0),
        TrafficoVista(core.Esito(200, {}), totali=0, unici=0),
        CommitVista(core.Esito(200, []), data=None, messaggio=None),
    )


def _sottomissione_ok():
    vista = SottomissioneVista(
        core.Esito(200, {}), titolo="Submission JOSS", stato="open",
        label=["0/pre-review-checks", "review"],
        creato="2026-08-07T00:00:00Z", aggiornato="2026-09-16T00:00:00Z",
        commenti=4, esito_commenti=core.Esito(200, []), commenti_letti=3,
        ultimi=[("2026-09-16T10:00:00Z", "referee", "Fix the tests", True),
                ("2026-09-14T09:00:00Z", "Strugiss", "Grazie, fatto", True),
                ("2026-08-10T12:00:00Z", "editor", "Benvenuto", False)],
        soglia_dt="2026-08-08T00:00:00+00:00", nuovi=2)
    return report.SottomissioneCasoVista("JOSS", "openjournals", "joss-reviews",
                                         11102, "2026-08-07", vista)


def _sottomissione_errore():
    vista = SottomissioneVista(core.Esito(404, {"message": "Not Found"}))
    return report.SottomissioneCasoVista("pyOpenSci", "pyOpenSci",
                                         "software-submission", 338,
                                         "2026-08-11", vista)


def _zenodo():
    viste = []
    for i in range(1, 8):
        viste.append(ZenodoVista(
            core.Esito(200, {}), titolo="Record %d" % i,
            pubblicazione="2026-08-%02d" % (10 + i),
            versione="v1.%d" % i, views=10 * i, uniche=5 * i,
            download=3 * i, unici=2 * i))
    viste.append(ZenodoVista(core.Esito(500, {"message": "boom"})))
    return ZenodoReportVista(viste=viste, tot_download=84, tot_views=280,
                             tot_uniche=140)


def _openalex():
    return OpenAlexVista(
        autore=AutoreVista(core.Esito(200, {}), nome="Alessandro Tulli",
                           lavori=5, citazioni=9, trovato=True),
        voci=[
            ("10.5281/zenodo.21938548", "PRL preprint",
             LavoroVista(core.Esito(200, {}), doi="10.5281/zenodo.21938548",
                         titolo="Observation of a Classical Prethermal Discrete "
                                "Time Crystal",
                         anno=2025, citazioni=4, trovato=True)),
            ("10.5281/zenodo.21893791", "dossier pi-echo", None),
            ("10.5281/zenodo.23247547", "research-timeline v0.3.0",
             LavoroVista(core.Esito(500, {"message": "boom"}),
                         doi="10.5281/zenodo.23247547")),
        ],
        trovati=1, citazioni_totali=4)


def _chaoss():
    piena = ChaossVista(
        esito=core.Esito(200, {}),
        bus_factor=BusFactorVista(n=3, top_login="Strugiss", top_commit=50,
                                  top_quota=62.5),
        frequenza=FrequenzaVista(n=3, media_sec=108000.0, min_sec=43200.0,
                                 max_sec=172800.0),
        esito_issue=core.Esito(200, [{"number": 1}]),
        totali=10, chiuse=5, closure_ratio=50.0, campione=10,
        tempo_mediano_sec=216000.0, senza_risposta=2,
        prima_num=1, prima_data="2026-08-01T00:00:00Z",
        prima_titolo="Prima issue", prima_tempo_sec=172800.0)
    errore = ChaossVista(esito=core.Esito(500, {"message": "boom"}),
                         esito_issue=core.Esito(500, {"message": "boom"}))
    return [("N47Lab", piena), ("TRILogos", errore)]


def _hn():
    return HnReportVista(
        viste=[
            HnVista("N47Lab", core.Esito(200, {}), nb_hits=4, rilevanti=2,
                    voci=[HnHitVista(objectID="1", titolo="N47Lab su HN",
                                     created_at="2026-09-16T10:00:00Z",
                                     punti=5, commenti=2),
                          HnHitVista(objectID="2", titolo="Secondo post")]),
            HnVista("TRILogos", core.Esito(200, {}), nb_hits=0, rilevanti=0),
        ],
        url_vista=HnVista("github.com/Strugiss", core.Esito(200, {}),
                          nb_hits=1, rilevanti=1,
                          voci=[HnHitVista(objectID="3", titolo="Repo N47Lab",
                                           created_at="2026-09-15T10:00:00Z",
                                           punti=1, commenti=0)]),
        rilevanti_totali=3, dedup_totali=2)


def _ecosystems():
    return EcosystemsReportVista(
        repos=[("N47Lab", EcoRepoVista(core.Esito(200, {}), stelle=7, fork=2,
                                       issue_aperte=1, licenza="MIT",
                                       sincronizzato="2026-09-16T08:00:00Z"))],
        pacchetto=EcoPacchettoVista(core.Esito(200, {}), nome="research-timeline",
                                    versioni=5, ultima_versione="0.2.3",
                                    ultima_data="2026-08-10T00:00:00Z",
                                    dipendenti_pacchetti=2, dipendenti_repo=3))


def _archive():
    return ArchiveReportVista(
        viste=[ArchiveQueryVista(
            "DOI PRL", '"zenodo.21938548"', core.Esito(200, {}), num_found=4,
            items=[ArchiveItemVista(identifier="a", titolo="Record PRL",
                                    data="2026-01-02"),
                   ArchiveItemVista(identifier="b", titolo="Copia archivio",
                                    data="2026-01-01")])],
        tot_found=4, tot_items=2)


def dati_golden():
    """ReportData fissa e deterministica usata da golden e test."""
    wf_ok = WorkflowVista(core.Esito(200, {}), "CI",
                          ".github/workflows/ci.yml", "active", 99)
    wf_dis = WorkflowVista(core.Esito(200, {}), "Docs",
                           ".github/workflows/docs.yml", "disabled_manually", 100)
    run_ok = RunVista(core.Esito(200, {}), 10, "CI", "main", "success",
                      "2026-09-10T10:00:00Z", 501)
    run_ko = RunVista(core.Esito(200, {}), 42, "CI", "main", "failure",
                      "2026-09-16T10:00:00Z", 9001)
    job_ok = JobFallitoVista(core.Esito(200, {}), "pytest", "Run pytest", 7001)
    job_senza_log = JobFallitoVista(core.Esito(200, {}), "docs", "-", 7002)
    ci = [
        _rc("N47Lab", [
            _wc(wf_ok, [_runc(run_ok, []),
                        _runc(run_ko, [_jc(job_ok, core.Esito(200, LOG)),
                                       _jc(job_senza_log, None)])]),
            _wc(wf_dis, []),
        ]),
        _rc("TRILogos", [_wc(WorkflowVista(core.Esito(404, {"message": "Not Found"})), [])]),
        _rc("research-timeline", []),
    ]
    menzioni = [
        MenzioniVista(termine="Strugiss", ok_ricerca=True, totale=5,
                      esterni_count=2,
                      voci=[("esterno/repo", "Issue", 5, "Segnalazione", "open",
                             "2026-09-01T10:00:00Z")], altri=1),
        MenzioniVista(termine="N47Lab", ok_ricerca=True, totale=0, esterni_count=0),
        MenzioniVista(termine="TRILogos", ok_ricerca=False,
                      errori=[("is:issue", core.Esito(403, {"message": "Forbidden"}))]),
    ]
    notifiche = NotificheVista(
        core.Esito(200, []), esito_accesso="OK", totale=2, non_lette=1,
        voci=[("NUOVA", "Issue", "Titolo notifica", "esterno/repo",
               "2026-09-14T00:00:00Z"),
              ("LETTA", "PullRequest", "Altra notifica", "esterno/repo",
               "2026-09-12T00:00:00Z")])
    return report.ReportData(
        repos=[_repo_ok(), _repo_errori(), _repo_vuoto()],
        sottomissioni=[_sottomissione_ok(), _sottomissione_errore()],
        menzioni=menzioni,
        ci=ci,
        notifiche=notifiche,
        statistiche={"stelle": 7, "fork": 2, "download": 11, "issue_aperte": 2,
                     "pr_aperte": 1, "notifiche_totali": 2, "notifiche_unread": 1},
        esito_notifiche="OK",
        zenodo=_zenodo(),
        pypi_recenti=PypiRecentVista(core.Esito(200, {}), last_day=2, last_week=14,
                                     last_month=60),
        pypi_complessivo=PypiOverallVista(core.Esito(200, {}), totale=1234,
                                          date_min="2026-08-01", date_max="2026-09-01"),
        pypi_meta=PypiMetaVista(core.Esito(200, {}), versione="0.2.3",
                                requires_python=">=3.11",
                                upload="2026-08-10T00:00:00Z"),
        openalex=_openalex(),
        chaoss=_chaoss(),
        hn=_hn(),
        ecosystems=_ecosystems(),
        archive=_archive(),
        azioni=["JOSS #11102: 2 commenti nuovi dopo il 2026-08-07",
                "Notifiche non lette: 1"],
        contatori=_contatori(),
        avvio=datetime.datetime(2026, 9, 17, 12, 0, 0),
        durata_sec=754.0,
        token_caratteri=40,
        notif_token_caratteri=15,
        client_usato="requests",
        versione="0.1.0",
    )


def genera():
    """Rigenera i due golden 0.1.0 e stampa i percorsi scritti.

    Va eseguito SOLO con il codice 0.1.0: dalla 0.2.0 la riga del totale Zenodo
    riporta 8 record (C3), quindi lo script si rifiuta di sovrascrivere i
    golden con un output che non sia quello congelato.
    """
    buffer = Buffer()
    report.render(dati_golden(), buffer, lingua="it")
    buffer.close()
    testo = buffer.testo()
    if "TOTALE Zenodo (7 record)" not in testo:
        print("ATTENZIONE: il codice corrente non produce il golden 0.1.0 "
              "(riga Zenodo a 7 record assente); file NON sovrascritti.")
        return 1
    os.makedirs(DATI, exist_ok=True)
    with open(GOLDEN_TXT, "w", encoding="utf-8", newline="\n") as f:
        f.write(testo)
    html_testo = report_html.costruisci_html(dati_golden(), lingua="it")
    with open(GOLDEN_HTML, "w", encoding="utf-8", newline="\n") as f:
        f.write(html_testo)
    print("Scritti: %s" % GOLDEN_TXT)
    print("Scritti: %s" % GOLDEN_HTML)
    return 0


if __name__ == "__main__":
    raise SystemExit(genera())
