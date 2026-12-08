# -*- coding: utf-8 -*-
"""Test unitari di n47lens.cli (F2): raccogli (FakeClient) e main (mock).

`raccogli` e' verificato su un FakeClient in memoria: struttura ReportData
completa, statistiche e azioni "RICHIEDE AZIONE?" (commenti nuovi, run CI
falliti, notifiche non lette/errore, GH_NOTIF_TOKEN mancante), meta e contatori.
`main` e' verificato con raccogli/render mockati e .env/percorso report
temporanei: token mancante (exit 1), fallback su directory temporanea e happy
path (exit 0, file creato e chiuso). ZERO rete, mai token reali (solo segnaposto).
Eseguibile con `python -m pytest Test\\test_cli.py -q`.
"""

import datetime
import os
import sys
from types import SimpleNamespace

import pytest

QUI = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(os.path.dirname(QUI), "Script")
if SCRIPT not in sys.path:
    sys.path.insert(0, SCRIPT)

from unittest.mock import patch

from n47lens import cli, config, core, report
from n47lens.github_api import (ChaossVista, JobFallitoVista,
                                       NotificheVista, RunVista)
from n47lens.openalex_api import OpenAlexVista
from n47lens.pypi_api import PypiMetaVista, PypiOverallVista, PypiRecentVista
from n47lens.zenodo_api import ZenodoReportVista

TOKEN_FINTO = "T" * 20
TOKEN_NOTIF = "N" * 15
ENV_PIENO = {"GH_NOTIF_TOKEN": TOKEN_NOTIF}

WORKFLOW_JSON = {"workflows": [{"name": "CI", "path": ".github/workflows/ci.yml",
                                "state": "active", "id": 5001}]}
RUN_FALLITO = {"run_number": 42, "name": "CI", "head_branch": "main",
               "conclusion": "failure", "status": "completed",
               "created_at": "2026-09-16T10:00:00Z", "id": 9001}
RUN_OK = {"run_number": 41, "name": "CI", "head_branch": "main",
          "conclusion": "success", "status": "completed",
          "created_at": "2026-09-10T10:00:00Z", "id": 9002}
JOB_FALLITO = {"name": "pytest", "conclusion": "failure", "id": 7001,
               "steps": [{"name": "Run pytest", "conclusion": "failure"}]}
LOG = "setup ok\n##[error]test_x fallito\nfine\n"
COMMENTO_NUOVO = {"created_at": "2026-08-10T12:00:00Z",
                  "user": {"login": "referee"}, "body": "fix richiesto"}
NOTIFICHE_JSON = [
    {"unread": True, "updated_at": "2026-09-14T08:00:00Z",
     "subject": {"title": "Issue", "type": "Issue"},
     "repository": {"full_name": "esterno/repo"}},
    {"unread": True, "updated_at": "2026-09-12T08:00:00Z",
     "subject": {"title": "PR", "type": "PullRequest"},
     "repository": {"full_name": "esterno/repo"}},
    {"unread": False, "updated_at": "2026-09-10T08:00:00Z",
     "subject": {"title": "vecchia", "type": "Issue"},
     "repository": {"full_name": "esterno/repo"}},
]


class FakeClient:
    """Client HTTP finto e configurabile: nessuna rete, risposte in memoria.

    Copre tutti gli endpoint usati da `cli.raccogli` (GitHub, Zenodo, PyPI,
    OpenAlex). `conclusione_run` sceglie run verdi o rossi; `commenti` decide i
    commenti nuovi JOSS; `notifiche_status`/`notifiche_lista` la sezione E.
    """

    def __init__(self, token=TOKEN_FINTO, conclusione_run="success",
                 commenti=None, notifiche_status=200, notifiche_lista=None,
                 log_status=200, contatori=None):
        self.token = token
        self.conclusione_run = conclusione_run
        self.commenti = list(commenti or [])
        self.notifiche_status = notifiche_status
        self.notifiche_lista = notifiche_lista
        self.log_status = log_status
        self.contatori = contatori if contatori is not None else core.Contatori()
        self.chiamate = []

    def get(self, url, token=None, params=None, raw_text=False, retry=True,
            non_github=False):
        self.chiamate.append(url)
        params = params or {}
        if "zenodo.org" in url:
            return core.Esito(200, {
                "metadata": {"title": "Record di prova", "publication_date": "2026-08-14",
                             "version": "v1"},
                "stats": {"views": 10, "unique_views": 5, "downloads": 3,
                          "unique_downloads": 2},
            })
        if "pypistats.org" in url:
            if "/overall" in url:
                return core.Esito(200, {"data": [{"date": "2026-08-01", "downloads": 20},
                                                 {"date": "2026-08-02", "downloads": 10}]})
            return core.Esito(200, {"data": {"last_day": 1, "last_week": 7,
                                             "last_month": 30}})
        if "pypi.org" in url:
            return core.Esito(200, {"info": {"version": "0.2.3",
                                             "requires_python": ">=3.9"},
                                    "urls": [{"upload_time": "2026-08-10T00:00:00Z"}]})
        if "api.openalex.org/authors" in url:
            return core.Esito(200, {"results": [{"display_name": "N47", "works_count": 1,
                                                 "cited_by_count": 0}]})
        if "api.openalex.org/works/" in url:
            return core.Esito(200, {"title": "Opera di prova",
                                    "publication_year": 2026, "cited_by_count": 0})
        if "/actions/jobs/" in url and url.endswith("/logs"):
            if self.log_status != 200:
                return core.Esito(self.log_status, {"message": "log non disponibile"})
            return core.Esito(200, LOG)
        if "/actions/runs/" in url and url.endswith("/jobs"):
            return core.Esito(200, {"jobs": [dict(JOB_FALLITO)]})
        if "/actions/workflows/" in url and url.endswith("/runs"):
            run = RUN_FALLITO if self.conclusione_run == "failure" else RUN_OK
            return core.Esito(200, {"workflow_runs": [dict(run)]})
        if url.endswith("/actions/workflows"):
            return core.Esito(200, dict(WORKFLOW_JSON))
        if url.endswith("/notifications"):
            if self.notifiche_status != 200:
                return core.Esito(self.notifiche_status, {"message": "errore notifiche"})
            return core.Esito(200, list(self.notifiche_lista or []))
        if url.endswith("/comments"):
            if "/joss-reviews/issues/11102/comments" in url:
                return core.Esito(200, [dict(c) for c in self.commenti])
            return core.Esito(200, [])
        if "/search/issues" in url:
            return core.Esito(200, {"items": []})
        if url.endswith("/contributors"):
            return core.Esito(200, [{"login": "Strugiss", "contributions": 10}])
        if "/traffic/" in url:
            return core.Esito(200, {"count": 10, "uniques": 5})
        if url.endswith("/commits"):
            return core.Esito(200, [{"commit": {"committer": {"date": "2026-09-15T00:00:00Z"},
                                                "message": "msg"}}])
        if "/issues/" in url:
            return core.Esito(200, {"title": "Submission", "state": "open", "labels": [],
                                    "created_at": "2026-08-07T00:00:00Z",
                                    "updated_at": "2026-08-08T00:00:00Z", "comments": 0})
        if url.endswith("/issues"):
            if params.get("state") == "all":
                return core.Esito(200, [])
            return core.Esito(200, [{"number": 1, "state": "open", "title": "t",
                                     "user": {"login": "Strugiss"}},
                                    {"number": 2, "state": "open", "title": "pr",
                                     "user": {"login": "Strugiss"},
                                     "pull_request": {"url": "x"}}])
        if url.endswith("/releases"):
            return core.Esito(200, [{"tag_name": "v1.0.0",
                                     "published_at": "2026-08-01T12:00:00Z",
                                     "assets": [{"download_count": 7}]}])
        return core.Esito(200, {"stargazers_count": 3, "forks_count": 1,
                                "subscribers_count": 2,
                                "pushed_at": "2026-09-15T00:00:00Z",
                                "created_at": "2026-01-01T00:00:00Z",
                                "visibility": "public", "archived": False})


def _raccogli(fake=None, env=None):
    fake = fake if fake is not None else FakeClient()
    env = ENV_PIENO if env is None else env
    return cli.raccogli(env, fake), fake


# ---------------------------------------------------------------- raccogli: struttura

def test_raccogli_struttura_completa():
    data, fake = _raccogli()
    assert isinstance(data, report.ReportData)
    assert len(data.repos) == len(config.REPOS) == 6
    for repo in data.repos:
        assert isinstance(repo, report.RepoTrafficoVista)
        assert repo.nome in config.REPOS
    assert len(data.sottomissioni) == len(config.CASI_SOTTOMISSIONE) == 2
    assert [c.num for c in data.sottomissioni] == [11102, 338]
    assert all(isinstance(c, report.SottomissioneCasoVista) for c in data.sottomissioni)
    assert len(data.menzioni) == len(config.TERMINI_MENZIONI)
    assert len(data.ci) == len(config.REPOS)
    assert isinstance(data.notifiche, NotificheVista)
    assert data.notifiche.esito_accesso == "OK"
    assert data.notif_token_caratteri == len(TOKEN_NOTIF)
    assert isinstance(data.zenodo, ZenodoReportVista)
    assert len(data.zenodo.viste) == len(config.ZENODO_RECORDS) == 8
    assert data.zenodo.tot_download == 24
    assert data.zenodo.tot_views == 80
    assert data.zenodo.tot_uniche == 40
    assert isinstance(data.pypi_recenti, PypiRecentVista)
    assert data.pypi_recenti.last_week == 7
    assert isinstance(data.pypi_complessivo, PypiOverallVista)
    assert data.pypi_complessivo.totale == 30
    assert data.pypi_complessivo.date_min == "2026-08-01"
    assert isinstance(data.pypi_meta, PypiMetaVista)
    assert data.pypi_meta.versione == "0.2.3"
    assert isinstance(data.openalex, OpenAlexVista)
    assert len(data.openalex.voci) == 8
    assert data.openalex.trovati == 8
    assert len(data.chaoss) == len(config.REPOS)
    for nome, vista in data.chaoss:
        assert nome in config.REPOS
        assert isinstance(vista, ChaossVista)
    assert data.azioni == []
    assert data.contatori is fake.contatori
    assert isinstance(data.avvio, datetime.datetime)
    assert data.durata_sec is not None and data.durata_sec >= 0
    assert data.token_caratteri == len(TOKEN_FINTO)
    assert data.client_usato in ("requests", "urllib")
    assert data.versione == cli.__version__


def test_raccogli_statistiche_dai_payload():
    data, fake = _raccogli()
    st = data.statistiche
    assert st["stelle"] == len(config.REPOS) * 3
    assert st["fork"] == len(config.REPOS) * 1
    assert st["download"] == len(config.REPOS) * 7
    assert st["issue_aperte"] == len(config.REPOS) * 1
    assert st["pr_aperte"] == len(config.REPOS) * 1
    assert st["notifiche_totali"] == 0
    assert st["notifiche_unread"] == 0
    assert set(st) == {"stelle", "fork", "download", "issue_aperte", "pr_aperte",
                       "notifiche_totali", "notifiche_unread"}


def test_raccogli_token_principale_mancante():
    data, _fake = _raccogli(FakeClient(token=None))
    assert data.token_caratteri == 0
    assert data.notif_token_caratteri == len(TOKEN_NOTIF)


def test_raccogli_senza_notif_token_non_chiama_notifiche():
    data, fake = _raccogli(env={})
    assert data.notifiche.esito_accesso == "assente"
    assert data.notif_token_caratteri is None
    assert data.azioni == ["GH_NOTIF_TOKEN mancante nel .env"]
    assert not any(url.endswith("/notifications") for url in fake.chiamate)


# ---------------------------------------------------------------- raccogli: azioni

def test_raccogli_azione_commenti_nuovi():
    fake = FakeClient(commenti=[dict(COMMENTO_NUOVO), dict(COMMENTO_NUOVO)])
    data, _fake = _raccogli(fake)
    assert data.azioni == ["JOSS #11102: 2 commenti nuovi dopo il 2026-08-07"]
    assert data.sottomissioni[0].vista.nuovi == 2
    assert data.sottomissioni[1].vista.nuovi == 0


def test_raccogli_azione_run_ci_falliti():
    fake = FakeClient(conclusione_run="failure")
    data, _fake = _raccogli(fake)
    attesa = "CI: %d run falliti (%s)" % (
        len(config.REPOS), ", ".join("%s#42" % n for n in config.REPOS))
    assert data.azioni == [attesa]
    assert data.statistiche["notifiche_totali"] == 0
    primo_repo = data.ci[0]
    runc = primo_repo.workflows[0].runs[0]
    assert isinstance(runc.vista, RunVista)
    assert runc.vista.conclusione == "failure"
    job = runc.jobs[0]
    assert isinstance(job.vista, JobFallitoVista)
    assert job.vista.nome == "pytest"
    assert job.log.ok is True
    assert data.contatori.log_scaricati == len(config.REPOS)


def test_raccogli_run_ci_ok_senza_job():
    data, _fake = _raccogli(FakeClient(conclusione_run="success"))
    assert data.azioni == []
    runc = data.ci[0].workflows[0].runs[0]
    assert runc.vista.conclusione == "success"
    assert runc.jobs == []
    assert data.contatori.log_scaricati == 0


def test_raccogli_log_ci_non_disponibile():
    fake = FakeClient(conclusione_run="failure", log_status=404)
    data, _fake = _raccogli(fake)
    job = data.ci[0].workflows[0].runs[0].jobs[0]
    assert job.log is not None and job.log.status == 404
    assert data.contatori.log_scaricati == len(config.REPOS)
    assert any(a.startswith("CI:") for a in data.azioni)


def test_raccogli_azione_notifiche_non_lette():
    fake = FakeClient(notifiche_lista=NOTIFICHE_JSON)
    data, _fake = _raccogli(fake)
    assert data.azioni == ["Notifiche non lette: 2"]
    assert data.statistiche["notifiche_totali"] == 3
    assert data.statistiche["notifiche_unread"] == 2


@pytest.mark.parametrize("status", [401, 403])
def test_raccogli_azione_notifiche_non_accessibili(status):
    fake = FakeClient(notifiche_status=status)
    data, _fake = _raccogli(fake)
    assert data.esito_notifiche == "HTTP %d" % status
    assert data.notifiche.esito.status == status
    assert data.azioni == ["Notifiche: GH_NOTIF_TOKEN non accessibile (HTTP %d)" % status]
    assert data.statistiche["notifiche_totali"] == 0


# ---------------------------------------------------------------- main

def test_main_token_mancante(tmp_path, monkeypatch, capsys):
    env_path = tmp_path / "prova.env"
    env_path.write_text("ALTRO_TOKEN=1\n", encoding="utf-8")
    report_path = tmp_path / "report.txt"
    monkeypatch.setattr(cli.config, "ENV_PATH", str(env_path))
    monkeypatch.setattr(cli.config, "ENV_PATHS", [str(env_path)])
    monkeypatch.setattr(cli.config, "REPORT_PATH", str(report_path))
    vietato = AssertionError("raccogli non deve partire senza GITHUB_TOKEN")
    with patch.object(cli, "raccogli", side_effect=vietato):
        codice = cli.main()
    assert codice == 1
    out = capsys.readouterr().out
    assert "ERRORE FATALE: GITHUB_TOKEN non trovato" in out
    assert str(env_path) in out
    assert "(nessun valore di token e' stato stampato)" in out
    assert not report_path.exists()


def test_main_token_vuoto(tmp_path, monkeypatch):
    env_path = tmp_path / "prova.env"
    env_path.write_text("GITHUB_TOKEN=\n", encoding="utf-8")
    monkeypatch.setattr(cli.config, "ENV_PATH", str(env_path))
    monkeypatch.setattr(cli.config, "ENV_PATHS", [str(env_path)])
    monkeypatch.setattr(cli.config, "REPORT_PATH", str(tmp_path / "report.txt"))
    with patch.object(cli, "raccogli", side_effect=AssertionError("non deve partire")):
        assert cli.main() == 1


def test_main_happy_path(tmp_path, monkeypatch):
    env_path = tmp_path / "prova.env"
    env_path.write_text("GITHUB_TOKEN=token-di-prova\n"
                        "GH_NOTIF_TOKEN=notif-di-prova\n", encoding="utf-8")
    report_path = tmp_path / "report.txt"
    monkeypatch.setattr(cli.config, "ENV_PATH", str(env_path))
    monkeypatch.setattr(cli.config, "ENV_PATHS", [str(env_path)])
    monkeypatch.setattr(cli.config, "REPORT_PATH", str(report_path))
    visto = {}
    data_finta = object()

    def finto_esegui(env, client, lingua=None, on_step=None, path=None,
                     report_path=None):
        visto["env"] = env
        visto["client"] = client
        return cli.runner.RisultatoRun(
            data=data_finta, testo="RENDER-FINTO\n", html="<html></html>")

    with patch.object(cli.runner, "esegui", side_effect=finto_esegui) as mock_esegui:
        codice = cli.main()

    assert codice == 0
    env, client = mock_esegui.call_args[0]
    assert env["GITHUB_TOKEN"] == "token-di-prova"
    assert client.token == "token-di-prova"
    assert client.contatori.chiamate == 0
    assert visto["env"] is env
    assert visto["client"] is client
    assert report_path.read_text(encoding="utf-8") == "RENDER-FINTO\n"


def test_main_fallback_report_non_scrivibile(tmp_path, monkeypatch):
    env_path = tmp_path / "prova.env"
    env_path.write_text("GITHUB_TOKEN=token-di-prova\n", encoding="utf-8")
    report_path = tmp_path / "cartella_inesistente" / "report_fallback.txt"
    monkeypatch.setattr(cli.config, "ENV_PATH", str(env_path))
    monkeypatch.setattr(cli.config, "ENV_PATHS", [str(env_path)])
    monkeypatch.setattr(cli.config, "REPORT_PATH", str(report_path))
    monkeypatch.setattr(cli, "tempfile",
                        SimpleNamespace(gettempdir=lambda: str(tmp_path)))

    def finto_esegui(env, client, lingua=None, on_step=None, path=None,
                     report_path=None):
        return cli.runner.RisultatoRun(
            data=object(), testo="FALLBACK-OK\n", html="<html></html>")

    with patch.object(cli.runner, "esegui", side_effect=finto_esegui):
        codice = cli.main()

    assert codice == 0
    fallback = tmp_path / "report_fallback.txt"
    assert not report_path.exists()
    assert fallback.read_text(encoding="utf-8") == "FALLBACK-OK\n"
