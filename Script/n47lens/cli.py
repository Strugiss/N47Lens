# -*- coding: utf-8 -*-
"""Orchestrazione ed entry point di N47Lens.

`raccogli(env, client)` esegue le sezioni nell'ordine del monolite (A-E, G-I, J),
assembla azioni ("RICHIEDE AZIONE?"), STATS, contatori e meta in una `ReportData`;
`main(argv)` legge configurazione e credenziali, crea il client HTTP e apre il
`Writer` (fallback su directory temporanea se il percorso del report non e'
scrivibile), chiama `raccogli` + `render` e chiude sempre il file in `finally`.
Ritorna 0 in caso di successo, 1 se `GITHUB_TOKEN` manca, 2 se la configurazione
non e' valida. Mai stampa dei token.
"""

import argparse
import datetime
import os
import sys
import tempfile
from types import SimpleNamespace

from . import __version__
from . import (archive_api, config, core, ecosystems_api, github_api, hn_api,
               openalex_api, pypi_api, report, report_html, zenodo_api)


def raccogli(env, client):
    """Raccolta completa (nessuna stampa): viste A-J + azioni + statistiche + meta."""
    avvio = datetime.datetime.now()
    contatori = client.contatori
    azioni = []
    statistiche = {
        "stelle": 0,
        "fork": 0,
        "download": 0,
        "issue_aperte": 0,
        "pr_aperte": 0,
        "notifiche_totali": 0,
        "notifiche_unread": 0,
    }

    repos = []
    release_date = {}
    for nome in config.REPOS:
        full = config.repo_full(nome)
        ana = github_api.anagrafica(client, full)
        iss = github_api.issue_aperte(client, full)
        rel = github_api.release(client, full)
        vis = github_api.traffico(client, full, "views")
        clo = github_api.traffico(client, full, "clones")
        com = github_api.ultimo_commit(client, full)
        repos.append(report.RepoTrafficoVista(nome, ana, iss, rel, vis, clo, com))
        if ana.esito.ok and isinstance(ana.esito.data, dict):
            statistiche["stelle"] += ana.stelle or 0
            statistiche["fork"] += ana.fork or 0
        if iss.esito.ok and isinstance(iss.esito.data, list):
            statistiche["issue_aperte"] += iss.n_issue
            statistiche["pr_aperte"] += iss.n_pr
        if rel.esito.ok and isinstance(rel.esito.data, list):
            statistiche["download"] += rel.download_totali
            release_date[nome] = rel.date

    sottomissioni = []
    for nome, org, repo, num, soglia in config.CASI_SOTTOMISSIONE:
        vista = github_api.sottomissione(client, (nome, org, repo, num, soglia))
        sottomissioni.append(report.SottomissioneCasoVista(nome, org, repo, num, soglia, vista))
        ec = vista.esito_commenti
        if ec is not None and ec.ok and isinstance(ec.data, list) and vista.nuovi:
            azioni.append("%s #%d: %d commenti nuovi dopo il %s" % (nome, num, vista.nuovi, soglia))

    menzioni = [github_api.menzioni(client, termine) for termine in config.TERMINI_MENZIONI]

    ci = []
    fallimenti = []
    for nome in config.REPOS:
        full = config.repo_full(nome)
        flusso = []
        for wv in github_api.workflow(client, full):
            wc = SimpleNamespace(vista=wv, runs=[])
            flusso.append(wc)
            if wv.nome is None and not wv.esito.ok:
                continue
            runs = github_api.run_recenti(client, full, wv.id, 2)
            if not runs or not runs[0].esito.ok:
                wc.runs = [SimpleNamespace(vista=rv, jobs=[]) for rv in runs]
                continue
            for rv in runs:
                runc = SimpleNamespace(vista=rv, jobs=[])
                if rv.conclusione == "failure":
                    fallimenti.append("%s#%s" % (nome, rv.numero))
                    jobs = github_api.job_falliti(client, full, rv.id)
                    if jobs and not jobs[0].esito.ok:
                        runc.jobs = [SimpleNamespace(vista=jv, log=None) for jv in jobs]
                    else:
                        for jv in jobs[:2]:
                            runc.jobs.append(SimpleNamespace(
                                vista=jv, log=github_api.log_job(client, full, jv.id)))
                wc.runs.append(runc)
        ci.append(SimpleNamespace(nome=nome, workflows=flusso))
    if fallimenti:
        azioni.append("CI: %d run falliti (%s)" % (len(fallimenti), ", ".join(fallimenti[:6])))

    notifiche = github_api.notifiche(client, env.get("GH_NOTIF_TOKEN"))
    esito_notifiche = notifiche.esito_accesso
    if esito_notifiche == "assente":
        azioni.append("GH_NOTIF_TOKEN mancante nel .env")
    elif notifiche.esito is not None and notifiche.esito.status in (401, 403):
        azioni.append("Notifiche: GH_NOTIF_TOKEN non accessibile (HTTP %d)" % notifiche.esito.status)
    if esito_notifiche == "OK":
        statistiche["notifiche_totali"] = notifiche.totale
        statistiche["notifiche_unread"] = notifiche.non_lette
        if notifiche.non_lette:
            azioni.append("Notifiche non lette: %d" % notifiche.non_lette)

    zenodo = zenodo_api.raccogli(client)
    pypi_recenti = pypi_api.recenti(client)
    pypi_complessivo = pypi_api.complessivo(client)
    pypi_meta = pypi_api.metadati(client)
    openalex = openalex_api.raccogli(client)

    chaoss = [(nome, github_api.chaoss(client, config.repo_full(nome), release_date.get(nome) or []))
              for nome in config.REPOS]

    hn = hn_api.raccogli(client, config.TERMINI_MENZIONI, config.OWNER)
    ecosystems = ecosystems_api.raccogli(
        client, [config.repo_full(nome) for nome in config.REPOS],
        config.ECOSYSTEMS_REGISTRY, config.PYPI_PACKAGE)
    archive = archive_api.raccogli(client, config.ARCHIVE_QUERIES)

    token = getattr(client, "token", None) or ""
    notif_token = env.get("GH_NOTIF_TOKEN") or ""
    return report.ReportData(
        repos=repos,
        sottomissioni=sottomissioni,
        menzioni=menzioni,
        ci=ci,
        notifiche=notifiche,
        statistiche=statistiche,
        esito_notifiche=esito_notifiche,
        zenodo=zenodo,
        pypi_recenti=pypi_recenti,
        pypi_complessivo=pypi_complessivo,
        pypi_meta=pypi_meta,
        openalex=openalex,
        chaoss=chaoss,
        hn=hn,
        ecosystems=ecosystems,
        archive=archive,
        azioni=azioni,
        contatori=contatori,
        avvio=avvio,
        durata_sec=(datetime.datetime.now() - avvio).total_seconds(),
        token_caratteri=len(token),
        notif_token_caratteri=len(notif_token) if notif_token else None,
        client_usato="requests" if core.HAVE_REQUESTS else "urllib",
        versione=__version__,
    )


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line parser for the ``n47lens`` command."""
    parser = argparse.ArgumentParser(
        prog="n47lens",
        description="Monitor the online presence of research outputs (GitHub, Zenodo, PyPI, OpenAlex).",
    )
    parser.add_argument("--config", metavar="PATH", help="TOML configuration file")
    parser.add_argument("--output", "-o", metavar="PATH", help="text report path")
    parser.add_argument("--html", metavar="PATH", help="HTML report path")
    parser.add_argument("--no-html", action="store_true", help="do not write the HTML report")
    parser.add_argument("--lang", choices=("it", "en"), help="report language")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def main(argv=None):
    """Entry point: config -> env -> client -> Writer -> raccogli + render.

    Returns 0 on success, 1 when GITHUB_TOKEN is missing, 2 when the
    configuration file is invalid.
    """
    parser = build_parser()
    args = parser.parse_args([] if argv is None else list(argv))

    if args.config:
        try:
            config.apply_config(config.load_config(args.config))
        except ValueError as exc:
            print(f"ERRORE: {exc}")
            return 2
    if args.lang:
        config.REPORT_LANGUAGE = args.lang

    env = {}
    file_env, _env_path, _errore = core.parse_env_any(config.ENV_PATHS)
    env.update(file_env)
    for key in ("GITHUB_TOKEN", "GH_NOTIF_TOKEN"):
        if os.environ.get(key):
            env[key] = os.environ[key]

    token = env.get("GITHUB_TOKEN")
    if not token:
        print("ERRORE FATALE: GITHUB_TOKEN non trovato nelle variabili d'ambiente o in %s"
              % ", ".join(config.ENV_PATHS))
        print("(nessun valore di token e' stato stampato)")
        return 1

    contatori = core.Contatori()
    client = core.ClientHttp(contatori)
    client.token = token
    report_path = args.output or config.REPORT_PATH
    try:
        writer = report.Writer(report_path)
    except OSError:
        writer = report.Writer(os.path.join(tempfile.gettempdir(),
                                            os.path.basename(report_path)))
    html_path = args.html or (os.path.splitext(writer.path)[0] + ".html")
    try:
        data = raccogli(env, client)
        report.render(data, writer)
        if not args.no_html:
            try:
                report_html.render_html(data, html_path)
            except Exception as exc:
                print("AVVISO: report HTML non generato (%s): %s" % (type(exc).__name__, exc))
    finally:
        writer.close()
    return 0


def entrypoint():
    """Console-script wrapper: pass the real command line to :func:`main`."""
    raise SystemExit(main(sys.argv[1:]))
