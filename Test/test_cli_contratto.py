# -*- coding: utf-8 -*-
"""Test di contratto cli.raccogli <-> report.sezione_d (sezione D, CI/Actions).

Il contratto e' documentato in `n47lens.report.sezione_d`: ogni workflow
ha `vista` + `runs`; ogni run ha `vista` (RunVista) + `jobs`; ogni job ha
`vista` (JobFallitoVista) + `log`. Il difetto origine era il disallineamento:
`cli.raccogli` passava run e job come viste dirette (AttributeError).

Solo stdlib: eseguibile con `python test_cli_contratto.py` o `python -m pytest`.
"""

import contextlib
import io
import os
import sys
import tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(os.path.dirname(QUI), "Script")
if SCRIPT not in sys.path:
    sys.path.insert(0, SCRIPT)

from n47lens import cli, config, core, report
from n47lens.github_api import JobFallitoVista, RunVista, WorkflowVista

RUN_FALLITO = {
    "run_number": 42,
    "name": "CI",
    "head_branch": "main",
    "conclusion": "failure",
    "status": "completed",
    "created_at": "2026-09-16T10:00:00Z",
    "id": 9001,
}

JOB_FALLITO = {
    "name": "pytest",
    "conclusion": "failure",
    "id": 7001,
    "steps": [{"name": "Run pytest", "conclusion": "failure"}],
}

LOG = "setup ok\n##[error]test_x fallito\nfine\n"


class FakeClient:
    """Client HTTP finto per `raccogli`: risponde 200 a tutti gli endpoint usati."""

    def __init__(self):
        self.contatori = core.Contatori()
        self.token = "x" * 40
        self.chiamate = []

    def get(self, url, token=None, params=None, raw_text=False, retry=True, non_github=False):
        self.chiamate.append(url)
        params = params or {}
        if "zenodo.org" in url:
            return core.Esito(200, {
                "metadata": {"title": "Record di prova", "publication_date": "2026-08-14",
                             "version": "v1"},
                "stats": {"views": 10, "unique_views": 5, "downloads": 3, "unique_downloads": 2},
            })
        if "pypistats.org" in url:
            return core.Esito(200, {"data": {"last_day": 1, "last_week": 7, "last_month": 30}})
        if "pypi.org" in url:
            return core.Esito(200, {"info": {"version": "0.2.3", "requires_python": ">=3.9"},
                                    "urls": [{"upload_time": "2026-08-10T00:00:00Z"}]})
        if "api.openalex.org/authors" in url:
            return core.Esito(200, {"results": [{"display_name": "N47",
                                                 "works_count": 1, "cited_by_count": 2}]})
        if "api.openalex.org/works/" in url:
            return core.Esito(200, {"title": "Opera di prova", "publication_year": 2026,
                                    "cited_by_count": 0})
        if url.endswith("/logs"):
            return core.Esito(200, LOG)
        if url.endswith("/jobs"):
            return core.Esito(200, {"jobs": [dict(JOB_FALLITO)]})
        if url.endswith("/runs"):
            return core.Esito(200, {"workflow_runs": [dict(RUN_FALLITO)]})
        if url.endswith("/actions/workflows"):
            return core.Esito(200, {"workflows": [{"name": "CI",
                                                   "path": ".github/workflows/ci.yml",
                                                   "state": "active", "id": 5001}]})
        if url.endswith("/comments"):
            return core.Esito(200, [])
        if "/search/issues" in url:
            return core.Esito(200, {"items": []})
        if url.endswith("/contributors"):
            return core.Esito(200, [{"login": "Strugiss", "contributions": 10}])
        if url.endswith("/releases"):
            return core.Esito(200, [])
        if "/traffic/" in url:
            return core.Esito(200, {"count": 1, "uniques": 1})
        if url.endswith("/commits"):
            return core.Esito(200, [{"commit": {"committer": {"date": "2026-09-15T00:00:00Z"},
                                                "message": "msg"}}])
        if "/issues/" in url:
            return core.Esito(200, {"title": "Submission", "state": "open", "labels": [],
                                    "created_at": "2026-08-07T00:00:00Z",
                                    "updated_at": "2026-08-08T00:00:00Z", "comments": 0})
        if url.endswith("/issues"):
            if params.get("state") == "all":
                return core.Esito(200, [{"number": 1, "state": "closed", "title": "t",
                                         "created_at": "2026-08-01T00:00:00Z",
                                         "user": {"login": "Strugiss"}}])
            return core.Esito(200, [])
        return core.Esito(200, {"stargazers_count": 1, "forks_count": 0,
                                "subscribers_count": 1, "pushed_at": "2026-09-15T00:00:00Z",
                                "created_at": "2026-01-01T00:00:00Z", "visibility": "public",
                                "archived": False})


def _raccogli():
    fake = FakeClient()
    with contextlib.redirect_stdout(io.StringIO()):
        data = cli.raccogli({}, fake)
    return data, fake


def _verifica_struttura_ci(data):
    assert data.ci is not None, "d.ci non popolato"
    assert len(data.ci) == len(config.REPOS), "d.ci: numero di repo inatteso"
    run_falliti = 0
    job_con_log = 0
    for rc in data.ci:
        assert isinstance(rc.nome, str) and rc.nome, "repo CI senza nome"
        assert isinstance(rc.workflows, list) and rc.workflows, "repo CI senza workflow"
        for wc in rc.workflows:
            assert isinstance(wc.vista, WorkflowVista), "workflow senza vista: %r" % (type(wc.vista),)
            assert isinstance(wc.runs, list), "workflow senza lista runs"
            for runc in wc.runs:
                assert isinstance(runc.vista, RunVista), "run senza vista: %r" % (type(runc.vista),)
                assert isinstance(runc.jobs, list), "run senza lista jobs"
                if runc.vista.conclusione != "failure":
                    continue
                run_falliti += 1
                for jc in runc.jobs:
                    assert isinstance(jc.vista, JobFallitoVista), \
                        "job senza vista: %r" % (type(jc.vista),)
                    assert hasattr(jc, "log"), "job senza campo log"
                    if jc.log is not None:
                        assert jc.log.ok, "log non scaricato nonostante il cap non raggiunto"
                        job_con_log += 1
    assert run_falliti > 0, "nessun run failure nel campione"
    assert job_con_log > 0, "nessun job failure con log nel campione"


def test_raccogli_contratto_ci():
    """cli.raccogli non solleva eccezioni e produce il contratto atteso da sezione_d."""
    data, _fake = _raccogli()
    _verifica_struttura_ci(data)


def test_sezione_d_scrive_senza_crash():
    """report.sezione_d scrive su un Writer temporaneo senza eccezioni."""
    data, _fake = _raccogli()
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "report.txt")
        writer = report.Writer(path)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                report.sezione_d(writer, data, lingua="it")
        finally:
            writer.close()
        with open(path, "r", encoding="utf-8") as f:
            testo = f.read()
    assert "D) CI / ACTIONS" in testo
    assert "Workflow: CI (.github/workflows/ci.yml)" in testo
    assert "run #42" in testo
    assert "job fallito: pytest | step: Run pytest" in testo
    assert "primo errore: test_x fallito" in testo


def main():
    test_raccogli_contratto_ci()
    test_sezione_d_scrive_senza_crash()
    print("PASS: 2/2 test di contratto cli/report (sezione D)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
