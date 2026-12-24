# -*- coding: utf-8 -*-
"""English catalog for the N47Lens text report (D-1: Python catalogs).

`TESTI` mirrors `i18n/it.py` key by key and placeholder by placeholder; the
alignment is enforced by `Test/test_i18n.py`. Dynamic values (repo names, HTTP
statuses, API messages) are data and are not translated.
"""

TESTI: dict[str, str] = {
    # ---------------------------------------------------------------- header
    "intestazione.titolo": "GITHUB CHECK — read-only report (N47Lens)",
    "intestazione.data": "Execution date: %(data)s (local)",
    "intestazione.client": (
        "HTTP client: %(client)s | Pause between calls: %(sleep).1fs | "
        "Timeout: %(timeout)ds | Retry: single on 429/5xx"
    ),
    "intestazione.token": (
        "Token: GITHUB_TOKEN present (%(caratteri)d chars), "
        "GH_NOTIF_TOKEN %(notif)s. (values never printed)"
    ),
    "intestazione.notif_presente": "present (%(n)d chars)",
    "intestazione.notif_assente": "MISSING",

    # ---------------------------------------------------------------- closing
    "chiusura.rate_limit": (
        "GitHub rate limit (last call): %(remaining)s remaining of %(limit)s"
    ),
    "chiusura.chiamate": (
        "Total HTTP calls: %(n)d (including retry repetitions)"
    ),
    "chiusura.copia": "Report copy saved to: %(percorso)s",

    # ---------------------------------------------------------------- common
    "comune.si": "yes",
    "comune.no": "no",
    "comune.parziale": " (partial, over 100)",
    "comune.nd": "n/a",
    "comune.non_raccolto": "   Not collected (collection not run).",
    "comune.dati_non_raccolti": "   Data not collected (collection not run).",
    "durata.giorni": "%(n).1f days",

    # ---------------------------------------------------------------- outcomes
    "esito.assente": "missing",
    "esito.risposta_inattesa": "unexpected response",
    "esito.nd": "n/a",

    # ---------------------------------------------------------------- A
    "a.titolo": "A) REPO TRAFFIC (%(n)d projects)",
    "a.repo_errore": "   ERROR: repo not readable (HTTP %(status)s)%(msg)s",
    "a.anagrafica": "   Stars: %(stelle)s | Forks: %(fork)s | Watchers: %(watchers)s",
    "a.push": (
        "   Last push: %(push)s | Created: %(creato)s | Visibility: %(visibilita)s | "
        "Archived: %(archiviato)s"
    ),
    "a.issue": "   Open issues: %(issue)d | Open PRs: %(pr)d%(parziale)s",
    "a.issue_errore": "   Issues/PRs: not readable (HTTP %(status)s)%(msg)s",
    "a.release_nessuna": "   Releases: none",
    "a.release_n": "   Releases: %(n)d",
    "a.release_voce": (
        "      - tag %(tag)s (%(data)s): %(asset)d assets, %(download)d downloads"
    ),
    "a.release_download": "   Total release downloads: %(n)d",
    "a.release_errore": "   Releases: not readable (HTTP %(status)s)%(msg)s",
    "a.views": "   Views 14d: %(totali)s total / %(unici)s unique",
    "a.views_errore": "   Views 14d: not accessible (HTTP %(status)s)%(msg)s",
    "a.clones": "   Clones 14d: %(totali)s total / %(unici)s unique",
    "a.clones_errore": "   Clones 14d: not accessible (HTTP %(status)s)%(msg)s",
    "a.commit": "   Last commit: %(data)s | %(messaggio)s",
    "a.commit_errore": "   Last commit: not readable (HTTP %(status)s)",

    # ---------------------------------------------------------------- B
    "b.titolo": "B) SUBMISSIONS (JOSS, pyOpenSci)",
    "b.caso": (
        "-- %(nome)s: %(org)s/%(repo)s#%(num)d (new comments after %(soglia)s) --"
    ),
    "b.errore": "   ERROR: issue not readable (HTTP %(status)s)%(msg)s",
    "b.label_nessuna": "none",
    "b.titolo_issue": "   Title: %(titolo)s",
    "b.stato_label": "   State: %(stato)s | Labels: %(label)s",
    "b.tempi": (
        "   Created: %(creato)s | Updated: %(aggiornato)s | "
        "Total comments: %(commenti)s"
    ),
    "b.commenti_nessuno": "   Comments: none",
    "b.commenti_ultimi": (
        "   Last 3 comments (newest first, out of %(n)d total):"
    ),
    "b.commento_voce": "      - %(data)s | %(login)s | %(tronco)s%(nuovo)s",
    "b.nuovo": "  [NEW]",
    "b.commento_recente": "   Most recent comment: %(login)s on %(data)s",
    "b.commenti_nuovi": (
        "   Comments dated from %(dal)s onward (that is, after %(soglia)s): %(n)d"
    ),
    "b.commenti_errore": "   Comments not readable (HTTP %(status)s)%(msg)s",

    # ---------------------------------------------------------------- C
    "c.titolo": "C) MENTIONS (search API; Strugiss repos excluded)",
    "c.termine": "-- Term: %(termine)s --",
    "c.errore": "   Search '%(suffisso)s' failed (HTTP %(status)s)%(msg)s",
    "c.risultati": (
        "   Total results (issues+PRs): %(totale)d | "
        "outside Strugiss repos: %(esterni)d"
    ),
    "c.nessun_esterno": "   No external results.",
    "c.voce": (
        "      - [%(fn)s] %(tipo)s #%(num)s: %(titolo)s | state=%(stato)s | "
        "upd. %(data)s"
    ),
    "c.altri": "      ... and %(n)d more external results",

    # ---------------------------------------------------------------- D
    "d.titolo": "D) CI / ACTIONS (last 2 runs per workflow)",
    "d.nessun_workflow": "   No workflows.",
    "d.actions_404": (
        "   No Actions/workflows (HTTP 404 - maybe repo without Actions or without access)."
    ),
    "d.workflow_errore": "   Workflows not readable (HTTP %(status)s)%(msg)s",
    "d.workflow": "   Workflow: %(nome)s (%(path)s)%(stato)s",
    "d.workflow_stato": " [state: %(stato)s]",
    "d.nessun_run": "      No runs.",
    "d.run_errore": "      Runs not readable (HTTP %(status)s)%(msg)s",
    "d.run": (
        "      - run #%(numero)s | %(nome)s | branch %(branch)s | "
        "%(conclusione)s | %(data)s"
    ),
    "d.nessun_job": "        no job marked failure in details",
    "d.jobs_errore": "        jobs not readable (HTTP %(status)s)%(msg)s",
    "d.job": "        failed job: %(nome)s | step: %(step)s",
    "d.log_limite": "        log not downloaded (limit %(n)d reached)",
    "d.primo_errore": "        first error: %(errore)s",
    "d.log_errore": "        log not available (HTTP %(status)s)%(msg)s",

    # ---------------------------------------------------------------- E
    "e.titolo": "E) NOTIFICATIONS (GH_NOTIF_TOKEN token)",
    "e.token_assente": (
        "   GH_NOTIF_TOKEN MISSING in the .env file -> section cannot run."
    ),
    "e.risposta_inattesa": "   NOTIFICATIONS: unexpected response from the server.",
    "e.non_accessibile": "   NOTIFICATIONS: not accessible (HTTP %(status)d)%(msg)s",
    "e.permesso": (
        "   The token exists but lacks the 'Notifications' permission (or has expired)."
    ),
    "e.errore": "   NOTIFICATIONS: error (HTTP %(status)s)%(msg)s",
    "e.ok": "   Access OK (HTTP 200). Notifications returned: %(n)d",
    "e.voce": "   - [%(stato)s] %(tipo)s | %(titolo)s | %(repo)s | %(data)s",
    "e.non_lette": "   Unread: %(n)d / %(totale)d",

    # ---------------------------------------------------------------- F
    "f.titolo": "F) SUMMARY",
    "f.stelle": "   Total stars (%(repo)d repos): %(n)d",
    "f.fork": "   Total forks: %(n)d",
    "f.download": "   Total release downloads: %(n)d",
    "f.issue": "   Open issues: %(issue)d | Open PRs: %(pr)d",
    "f.notifiche": (
        "   Notifications: %(totali)d total, %(unread)d unread (access: %(esito)s)"
    ),
    "f.richiede_azione": "   ACTION REQUIRED?",
    "f.azione_si": "   - YES: %(azione)s",
    "f.azione_no": "   - NO: no action required.",

    # ---------------------------------------------------------------- G
    "g.titolo": "G) ZENODO (public records, no token)",
    "g.record": "-- %(nome)s (zenodo.%(rid)s) --",
    "g.errore": "   ERROR (HTTP %(status)s)%(msg)s",
    "g.titolo_record": "   Title: %(titolo)s",
    "g.pubblicato": (
        "   Published: %(data)s | Version: %(versione)s | DOI: 10.5281/zenodo.%(rid)s"
    ),
    "g.statistiche": (
        "   Views: %(views)s (%(uniche)s unique) | Downloads: %(download)s "
        "(%(unici)s unique)"
    ),
    "g.totale": (
        "   ZENODO TOTAL (%(n)d records): %(download)d total downloads | "
        "%(views)d views (%(uniche)d unique)"
    ),

    # ---------------------------------------------------------------- H
    "h.titolo": "H) PYPI (package %(pacchetto)s)",
    "h.titolo_multi": "H) PYPI (%(n)d packages)",
    "h.nessun_pacchetto": "   No PyPI package configured.",
    "h.recenti_non_raccolti": (
        "   Recent downloads: not collected (collection not run)."
    ),
    "h.retry": (
        "   %(nome)s not available (HTTP %(status)s): 1 retry after "
        "%(secondi)d seconds..."
    ),
    "h.nome_recenti": "'recent' statistics",
    "h.nome_complessivo": "Overall total",
    "h.recenti": (
        "   Recent downloads: last day %(giorno)s | last week %(settimana)s | "
        "last month %(mese)s"
    ),
    "h.recenti_rate": (
        "   Recent downloads: rate-limited, try again later (HTTP %(status)s)"
    ),
    "h.complessivo_non_raccolto": (
        "   Overall total: not collected (collection not run)."
    ),
    "h.complessivo": (
        "   Overall total (excluding mirrors): %(n)d downloads (%(intervallo)s)"
    ),
    "h.intervallo": "from %(min)s to %(max)s",
    "h.intervallo_ignoto": "unknown interval",
    "h.complessivo_rate": (
        "   Overall total: rate-limited, try again later (HTTP %(status)s)"
    ),
    "h.meta_non_raccolta": (
        "   Current version: not collected (collection not run)."
    ),
    "h.meta": (
        "   Current version: %(versione)s | requires_python: %(python)s | "
        "upload: %(upload)s"
    ),
    "h.meta_errore": "   Current version: not readable (HTTP %(status)s)%(msg)s",

    # ---------------------------------------------------------------- I
    "i.titolo": "I) CITATIONS (OpenAlex)",
    "i.autore_non_raccolto": (
        "   Author: not available (collection not run)."
    ),
    "i.autore": "   Author (ORCID %(orcid)s): %(nome)s",
    "i.lavori": "   Works: %(lavori)s | Total citations: %(citazioni)s",
    "i.autore_assente": (
        "   Author ORCID %(orcid)s: no OpenAlex profile found"
    ),
    "i.autore_errore": "   Author: not available (HTTP %(status)s)%(msg)s",
    "i.doi_titolo": (
        "   Zenodo record DOIs on OpenAlex (only those found):"
    ),
    "i.doi_assente": "      - %(doi)s (%(nome)s): not indexed yet",
    "i.doi_errore": "      - %(doi)s (%(nome)s): error (HTTP %(status)s)%(msg)s",
    "i.doi": (
        "      - %(doi)s (%(nome)s): %(titolo)s | year %(anno)s | "
        "citations %(citazioni)s"
    ),
    "i.record": (
        "   Indexed records: %(trovati)d of %(totali)d | "
        "total citations: %(citazioni)d"
    ),

    # ---------------------------------------------------------------- J
    "j.titolo": "J) CHAOSS-LITE (bus factor, release frequency, issue times)",
    "j.bf_errore": "   Bus factor: not readable (HTTP %(status)s)%(msg)s",
    "j.bf": (
        "   Raw bus factor: %(n)d contributor%(parziale)s | top: %(login)s "
        "(%(commit)d commits, %(quota).1f%% of total)"
    ),
    "j.bf_nd": "   Bus factor: n/a (no contributors)",
    "j.frequenza": (
        "   Release frequency: %(n)d releases | average interval %(media).1f days "
        "(min %(min).1f, max %(max).1f)"
    ),
    "j.frequenza_nd": "   Release frequency: n/a (%(n)d releases)",
    "j.issue_errore": "   Issues: not readable (HTTP %(status)s)%(msg)s",
    "j.issue_nd": "   Issues: n/a (no issues)",
    "j.issue": (
        "   Issues: %(totali)d total (%(chiuse)d closed, closure ratio "
        "%(ratio).0f%%)%(parziale)s"
    ),
    "j.tempo": (
        "   Median time to first response (sample %(campione)d issues): %(tempo)s"
    ),
    "j.tempo_nd": (
        "   Median time to first response: n/a (no comments from other users in the sample)"
    ),
    "j.senza": (
        "   Unanswered issues in the sample: %(senza)d of %(campione)d"
    ),
    "j.prima": (
        "   First issue (oldest): #%(num)s of %(data)s '%(titolo)s' -> "
        "first response in %(tempo)s"
    ),
    "j.prima_nd": (
        "   First issue (oldest): #%(num)s of %(data)s '%(titolo)s' -> "
        "first response n/a"
    ),

    # ---------------------------------------------------------------- K
    "k.titolo": (
        "K) EXTERNAL MENTIONS (Hacker News, Ecosyste.ms, Internet Archive)"
    ),
    "k.hn": "-- Hacker News (hn.algolia.com) --",
    "k.hn_ricerche": (
        "   Searches: %(n)d (%(termini)d terms + repo link) | "
        "relevant hits (dedup): %(rilevanti)d"
    ),
    "k.hn_errore": (
        '   Search "%(etichetta)s" failed (HTTP %(status)s)%(msg)s'
    ),
    "k.hn_inattesa": '   Search "%(etichetta)s": unexpected response',
    "k.hn_hit": '   - "%(etichetta)s": %(n)d hits',
    "k.hn_top": (
        '   - "%(etichetta)s": %(n)d hits | top: "%(titolo)s" (%(data)s, '
        "%(punti)s points, %(commenti)s comments)"
    ),
    "k.hn_top_coda": (
        '      top: "%(titolo)s" (%(data)s, %(punti)s points, %(commenti)s comments)'
    ),
    "k.hn_link_errore": (
        "   Repo link search (github.com/%(owner)s) failed "
        "(HTTP %(status)s)%(msg)s"
    ),
    "k.hn_link_inattesa": (
        "   Repo link search (github.com/%(owner)s): unexpected response"
    ),
    "k.hn_link": "   Repo links (github.com/%(owner)s): %(n)d hits",
    "k.eco": "-- Ecosyste.ms (repos.ecosyste.ms, packages.ecosyste.ms) --",
    "k.eco_404": "   %(nome)s: not indexed (HTTP 404)",
    "k.eco_errore": "   %(nome)s: HTTP error %(status)s%(msg)s",
    "k.eco_repo": (
        "   %(nome)s: %(stelle)s stars | %(fork)s forks | %(issue)s issues | "
        "license %(licenza)s | sync. %(data)s"
    ),
    "k.eco_pkg_404": (
        "   Package %(nome)s (%(registro)s): not indexed (HTTP 404)"
    ),
    "k.eco_pkg_errore": (
        "   Package %(nome)s (%(registro)s): HTTP error %(status)s%(msg)s"
    ),
    "k.eco_pkg_non_configurato": "   PyPI package: not configured.",
    "k.eco_pkg": (
        "   Package %(nome)s (%(registro)s): %(versione)s of %(data)s | "
        "%(versioni)s versions | dependents: %(pacchetti)s packages / %(repo)s repos"
    ),
    "k.ia": "-- Internet Archive (archive.org) --",
    "k.ia_errore": "   %(etichetta)s: search failed (HTTP %(status)s)",
    "k.ia_inattesa": (
        "   %(etichetta)s: unexpected response (archive unavailable for the query)"
    ),
    "k.ia_item": "   %(etichetta)s: %(n)d items",
    "k.ia_top": '   %(etichetta)s: %(n)d items | top: "%(titolo)s" (%(data)s)',
    "k.ia_top_coda": '      top: "%(titolo)s" (%(data)s)',
    "k.ia_nota": (
        "   Note: Internet Archive results are full-text matches (not exact)."
    ),

    # ---------------------------------------------------------------- actions
    "azione.commenti_nuovi": (
        "%(nome)s #%(num)d: %(nuovi)d new comments after %(soglia)s"
    ),
    "azione.ci_falliti": "CI: %(n)d failed runs (%(lista)s)",
    "azione.notif_token_mancante": "GH_NOTIF_TOKEN missing in .env",
    "azione.notifiche_non_accessibili": (
        "Notifications: GH_NOTIF_TOKEN not accessible (HTTP %(status)d)"
    ),
    "azione.notifiche_non_lette": "Unread notifications: %(n)d",
}

# HTML report catalog (F3): mirrors `i18n/it.py` key by key; alignment and
# placeholders are enforced by `Test/test_i18n.py`. Templates may contain
# markup; dynamic parameters are escaped by `t_html`.
HTML: dict[str, str] = {
    # ---------------------------------------------------------------- header
    "html.brand": "N47Lens",
    "html.sigillo": "read-only report",

    # ---------------------------------------------------------------- hero
    "html.hero.titolo": "Publication monitoring report",
    "html.hero.fonti": ("GitHub · JOSS/pyOpenSci · Zenodo · PyPI · OpenAlex · CHAOSS · "
                        "Hacker News · Ecosyste.ms · Internet Archive"),
    "html.hero.esecuzione": "Run:",
    "html.hero.durata": "Duration:",
    "html.hero.versione": "Version:",
    "html.hero.client": "Client:",
    "html.hero.chiamate": "HTTP calls:",
    "html.hero.locale": "(local)",
    "html.nd": "n/a",

    # ---------------------------------------------------------------- actions
    "html.azione.titolo_no": "Action required? No — no action required",
    "html.azione.titolo_si": "Action required? Yes — %(n)d items",
    "html.azione.tooltip": "Action required",
    "html.azione.nota": ("The items above are informational: this report makes no "
                         "changes automatically."),

    # ---------------------------------------------------------------- KPI
    "html.kpi.stelle": "stars (%(n)d repos)",
    "html.kpi.fork": "forks",
    "html.kpi.download_release": "GitHub release downloads",
    "html.kpi.download_pypi": "total PyPI downloads",
    "html.kpi.download_zenodo": "Zenodo downloads",
    "html.kpi.notifiche": "GitHub notifications",
    "html.kpi.rate": "GitHub rate limit",
    "html.kpi.stelle_totali": "total stars",
    "html.kpi.issue_pr": "open issues / PRs",
    "html.kpi.notifiche_lab": "notifications",
    "html.kpi.citazioni": "OpenAlex citations",
    "html.kpi.issue_pr_n": "open issues · %(n)d PRs",
    "html.kpi.notifiche_n": "notifications · %(n)d unread",

    # ---------------------------------------------------------------- index
    "html.indice.titolo": "Index — click a section",
    "html.sezione.a.indice": "Repo traffic",
    "html.sezione.b.indice": "Submissions",
    "html.sezione.c.indice": "GitHub mentions",
    "html.sezione.d.indice": "CI / Actions",
    "html.sezione.e.indice": "Notifications",
    "html.sezione.f.indice": "Summary",
    "html.sezione.g.indice": "Zenodo",
    "html.sezione.h.indice": "PyPI",
    "html.sezione.i.indice": "Citations",
    "html.sezione.j.indice": "CHAOSS-lite",
    "html.sezione.k.indice": "External mentions",

    # ---------------------------------------------------------------- sections
    "html.sezione.a.titolo": "Repo traffic — %(n)d projects",
    "html.sezione.b.titolo": "Submissions — JOSS, pyOpenSci",
    "html.sezione.c.titolo": "GitHub mentions — search API",
    "html.sezione.d.titolo": "CI / Actions — last 2 runs per workflow",
    "html.sezione.e.titolo": "GitHub notifications",
    "html.sezione.f.titolo": "Summary",
    "html.sezione.g.titolo": "Zenodo — public records",
    "html.sezione.h.titolo": "PyPI — package %(pacchetto)s",
    "html.sezione.i.titolo": "Citations — OpenAlex",
    "html.sezione.j.titolo": "CHAOSS-lite — bus factor, releases, issue times",
    "html.sezione.k.titolo": (
        "External mentions — Hacker News, Ecosyste.ms, Internet Archive"
    ),

    # ---------------------------------------------------------------- states
    "html.stato.non_raccolta": "not collected",
    "html.stato.rate_limit": "rate limit",
    "html.stato.errore_http": "error (HTTP %(status)s)",
    "html.stato.parziale": "partial",
    "html.stato.non_indicizzato": "not indexed",
    "html.stato.ok": "OK",
    "html.stato.non_lette": "%(n)d unread",
    "html.stato.token_assente": "token missing",
    "html.stato.risposta_inattesa": "unexpected response",
    "html.stato.errore_n": "error %(n)d",
    "html.stato.rate_limit_429": "rate limit 429",
    "html.stato.azioni_n": "%(n)d actions",
    "html.stato.nessuna_azione": "no action",

    # ---------------------------------------------------------------- A
    "html.a.tabella.repo": "Repo",
    "html.a.tabella.stelle": "Stars",
    "html.a.tabella.fork": "Forks",
    "html.a.tabella.issue": "Issues",
    "html.a.tabella.pr": "PRs",
    "html.a.tabella.views": "Views 14d",
    "html.a.tabella.clones": "Clones 14d",
    "html.a.tabella.release": "Releases",
    "html.a.tabella.push": "Last push",
    "html.a.release_n": "%(n)d releases",
    "html.a.release_tag": "%(tag)s (%(data)s)",
    "html.a.release_coda": ", ...",
    "html.a.release_download": " · downloads: %(n)d",
    "html.a.release_nessuna": "no releases",
    "html.a.release_errore": (
        '<span class="errore-riga">releases not readable (HTTP %(status)s)</span>'
    ),
    "html.a.commit": "%(data)s — “%(messaggio)s”",
    "html.a.commit_nessuno": "no commits",
    "html.a.commit_errore": (
        '<span class="errore-riga">not readable (HTTP %(status)s)</span>'
    ),
    "html.a.ultimo_commit": " · last commit: ",
    "html.a.dettaglio": "Release and last commit details (%(n)d repos)",
    "html.a.nota": (
        "Views and Clones are “total / unique” over the last 14 "
        "days. Empty columns count as 0, not “missing data”."
    ),
    "html.a.nessun_repo": "No repos collected.",

    # ---------------------------------------------------------------- B
    "html.b.stato_aperta": "open · awaiting",
    "html.b.stato_rifiutata": "closed · rejected",
    "html.b.stato_chiusa": "closed",
    "html.b.errore_issue": (
        '<p class="errore-riga" style="margin:0">Issue not readable '
        '(HTTP %(status)s)%(msg)s</p>'
    ),
    "html.b.label_nessuna": "none",
    "html.b.meta": (
        "Title: “%(titolo)s” · Created %(creato)s · "
        "Updated %(aggiornato)s · Comments: %(commenti)s · Labels: %(label)s"
    ),
    "html.b.commenti_nessuno": "Comments: none.",
    "html.b.nuovo": "NEW",
    "html.b.commenti_soglia": (
        "New comments after the threshold (%(soglia)s): <b>%(nuovi)s</b>."
    ),
    "html.b.commenti_errore": "Comments not readable (HTTP %(status)s)%(msg)s",
    "html.b.nessun_caso": "No submission cases collected.",

    # ---------------------------------------------------------------- C
    "html.c.tabella.termine": "Term",
    "html.c.tabella.risultati": "Results",
    "html.c.tabella.esterni": "External",
    "html.c.tabella.nota": "Note",
    "html.c.nessuna_ricerca": "No searches run.",
    "html.c.nota_errore": (
        '<span class="errore-riga">search failed '
        '(HTTP %(status)s)</span>'
    ),
    "html.c.nota_fallita": "search failed",
    "html.c.nota_nessun_esterno": "no external results",
    "html.c.nota_mostrati": "%(n)d shown",
    "html.c.nota_altri": " · %(n)d more not shown",

    # ---------------------------------------------------------------- D
    "html.d.tabella.repo": "Repo",
    "html.d.tabella.workflow": "Workflow",
    "html.d.tabella.run": "Run",
    "html.d.tabella.esito": "Outcome",
    "html.d.tabella.data": "Date",
    "html.d.nessun_workflow": "no workflows",
    "html.d.nessuna_actions": "no Actions (404)",
    "html.d.errore_http": "error (HTTP %(status)s)",
    "html.d.nessun_run": "no runs",
    "html.d.run_non_leggibili": "runs not readable (HTTP %(status)s)",
    "html.d.successo": "success",
    "html.d.fallito": "failed",
    "html.d.nessun_job": (
        "%(nome)s: no job marked failure in the details of run #%(num)s."
    ),
    "html.d.jobs_non_leggibili": (
        "%(nome)s run #%(num)s: jobs not readable (HTTP %(status)s)%(msg)s"
    ),
    "html.d.job_fallito": "Failed job %(nome)s | step: %(step)s",
    "html.d.log_limite": " — log not downloaded (limit %(n)d reached)",
    "html.d.primo_errore": " — first error: %(errore)s",
    "html.d.log_non_disponibile": " — log not available (HTTP %(status)s)%(msg)s",
    "html.d.nessun_workflow_raccolta": "No workflows collected.",

    # ---------------------------------------------------------------- E
    "html.comune.non_eseguita": "Collection not run.",
    "html.e.token_titolo": "Notifications cannot run (missing token)",
    "html.e.token_corpo": (
        '<p style="margin:0">GH_NOTIF_TOKEN missing in '
        '<span class="mono">.env</span>: this section cannot run.</p>'
    ),
    "html.e.token_istruzioni": (
        '<p class="nota">What to do: create '
        '<span class="mono">GH_NOTIF_TOKEN</span> with '
        'the “Notifications” permission and update the '
        '<span class="mono">.env</span> file. '
        'No token is ever shown in this report.</p>'
    ),
    "html.e.inattesa_titolo": "Notifications: unexpected response from the server",
    "html.e.inattesa_corpo": (
        '<p style="margin:0">The server replied in an unexpected format: '
        'try again on the next run.</p>'
    ),
    "html.e.permesso_titolo": "Notifications not accessible (HTTP %(status)d)",
    "html.e.permesso_corpo": (
        '<p style="margin:0">The token exists but lacks the '
        '<span class="mono">Notifications</span> permission (or has expired).</p>'
    ),
    "html.e.permesso_istruzioni": (
        '<p class="nota">What to do: regenerate '
        '<span class="mono">GH_NOTIF_TOKEN'
        '</span> with the “Notifications” permission among the token permissions '
        'and update the <span class="mono">.env</span> file. '
        'No token is ever shown in this report.</p>'
    ),
    "html.e.errore_titolo": "Notifications: error (HTTP %(status)s)%(msg)s",
    "html.e.errore_corpo": (
        '<p style="margin:0">Error not related to permissions: try again on '
        'the next run.</p>'
    ),
    "html.e.accesso_ok_nessuna": "Access OK (HTTP 200). No notifications.",
    "html.e.non_lette": "Unread: <b>%(n)d</b> / %(totale)d.",

    # ---------------------------------------------------------------- G
    "html.g.tabella.record": "Record",
    "html.g.tabella.doi": "DOI",
    "html.g.tabella.pubblicato": "Published",
    "html.g.tabella.views": "Views",
    "html.g.tabella.download": "Downloads",
    "html.g.totale": "Total: %(download)s downloads · %(views)s views (%(uniche)s unique)",

    # ---------------------------------------------------------------- H
    "html.h.recenti_non_raccolti": "Recent downloads: not collected.",
    "html.h.recenti": (
        "Recent downloads: last day <b>%(giorno)s</b> · "
        "last week <b>%(settimana)s</b> · last month <b>%(mese)s</b>."
    ),
    "html.h.nome_recenti": "“recent” statistics",
    "html.h.complessivo_non_raccolto": "Overall total: not collected.",
    "html.h.complessivo_etichetta": "Overall total (excluding mirrors):",
    "html.h.complessivo_valore": '<span class="mono">%(totale)s downloads</span> %(intervallo)s.',
    "html.h.intervallo": "from %(min)s to %(max)s",
    "html.h.intervallo_ignoto": "unknown interval",
    "html.h.nome_complessivo": "Overall total",
    "html.h.meta_non_raccolta": "Current version: not collected.",
    "html.h.non_configurato": "No PyPI package configured.",
    "html.h.meta_etichetta": "Current version:",
    "html.h.meta_valore": (
        '<span class="mono">%(versione)s</span> · requires_python '
        '<span class="mono">%(python)s</span> · upload %(upload)s.'
    ),
    "html.h.meta_errore": "Current version: not readable (HTTP %(status)s)%(msg)s",
    "html.h.titolo_card": 'PyPI — package <span class="mono">%(pacchetto)s</span>',
    "html.h.pypi_429_retry": (
        "%(nome)s not available (HTTP 429): PyPI responded rate-limited, "
        "1 retry after %(secondi)d seconds without success: try again later."
    ),
    "html.h.pypi_429": (
        "%(nome)s not available (HTTP 429): PyPI responded rate-limited: "
        "try again later."
    ),
    "html.h.pypi_errore": "%(nome)s not available (HTTP %(status)s)%(msg)s",

    # ---------------------------------------------------------------- I
    "html.i.tabella.doi": "Zenodo DOI",
    "html.i.tabella.lavoro": "Work",
    "html.i.tabella.anno": "Year",
    "html.i.tabella.citazioni": "Citations",
    "html.i.errore_http": "error (HTTP %(status)s)",
    "html.i.autore_non_disponibile": (
        "Author: not available (collection not run)."
    ),
    "html.i.autore": (
        "Author (ORCID %(orcid)s): %(nome)s · works: %(lavori)s · citations: %(citazioni)s."
    ),
    "html.i.autore_non_trovato": (
        "OpenAlex author profile for ORCID %(orcid)s: not found yet "
        "(no alarm: normal for new ORCIDs)."
    ),
    "html.i.autore_errore": "Author: not available (HTTP %(status)s)%(msg)s",
    "html.i.totale": (
        "Indexed records: %(trovati)s of %(totali)s · total citations: "
        "%(citazioni)s"
    ),

    # ---------------------------------------------------------------- J
    "html.j.tabella.repo": "Repo",
    "html.j.tabella.bus_factor": "Bus factor",
    "html.j.tabella.frequenza": "Release frequency",
    "html.j.tabella.issue": "Issues",
    "html.j.nota": (
        "“Bus factor 1” means: the whole project rests on "
        "a single person. This is the expected value for an individual lab; "
        "no alarm."
    ),
    "html.j.bus_errore": (
        '<span class="errore-riga">not readable (HTTP %(status)s)</span>'
    ),
    "html.j.bus_parziale": " (partial, over 100)",
    "html.j.bus": (
        "%(n)s contributor%(plurale)s%(parziale)s (%(top)s, %(quota).0f%%)"
    ),
    "html.j.bus_nd": "n/a (no contributors)",
    "html.j.frequenza": "%(n)d releases · average %(media).1f days",
    "html.j.frequenza_nd": "n/a (%(n)d releases)",
    "html.j.issue_errore": (
        '<span class="errore-riga">not readable (HTTP %(status)s)</span>'
    ),
    "html.j.issue_nd": "n/a (no issues)",
    "html.j.issue": (
        "%(totali)d total (%(chiuse)d closed, closure ratio %(ratio).0f%%)%(parziale)s"
    ),
    "html.j.tempo": (
        "median time to first response: %(tempo)s (sample of %(campione)d issues)"
    ),
    "html.j.tempo_nd": (
        "median time to first response: n/a (sample of %(campione)d)"
    ),
    "html.j.senza": "unanswered: %(senza)d of %(campione)d",
    "html.j.prima": "first issue #%(num)s of %(data)s: “%(titolo)s”",

    # ---------------------------------------------------------------- K
    "html.k.hn_titolo": "Hacker News",
    "html.k.hn_url": "(hn.algolia.com)",
    "html.k.non_raccolto": "Not collected (collection not run).",
    "html.k.hn_riepilogo": (
        "%(n)d searches (%(termini)d terms + repo link) · relevant hits "
        "after precision and dedup: <b>%(rilevanti)s</b>."
    ),
    "html.k.hn_nessuna": (
        "No mentions found: expected for a new lab; "
        "no action."
    ),
    "html.k.voce_errore": (
        '<span class="errore-riga">search '
        'failed (HTTP %(status)s)</span>'
    ),
    "html.k.voce_inattesa": (
        '<span class="errore-riga">unexpected '
        'response</span>'
    ),
    "html.k.voce_hit": "%(n)d hits",
    "html.k.voce_top": (
        "%(n)d hits · top: “%(titolo)s” (%(data)s, %(punti)s points, "
        "%(commenti)s comments)"
    ),
    "html.k.eco_titolo": "Ecosyste.ms",
    "html.k.eco_url": "(repos.ecosyste.ms, packages.ecosyste.ms)",
    "html.k.eco_errore_vista": (
        '<span class="errore-riga">'
        'error (no view)</span>'
    ),
    "html.k.eco_non_indicizzato": (
        '<span class="badge '
        'b-neutro">not indexed (404)</span>'
    ),
    "html.k.eco_informativo": (
        " — informational, not "
        "an error."
    ),
    "html.k.eco_errore": (
        '<span class="errore-riga">'
        'HTTP error %(status)s%(msg)s</span>'
    ),
    "html.k.eco_repo": (
        "%(stelle)s stars · %(fork)s forks · %(issue)s issues · "
        "license %(licenza)s · sync. %(data)s"
    ),
    "html.k.pacchetto": (
        'Package <span class="mono">%(nome)s</span> (%(registro)s): %(versione)s of %(data)s · '
        '%(versioni)s versions · dependents: %(pacchetti)s packages / %(repo)s repos'
    ),
    "html.k.pacchetto_404": (
        'Package <span class="mono">%(nome)s</span> (%(registro)s): <span '
        'class="badge b-neutro">not indexed (404)</span> — '
        'informational.'
    ),
    "html.k.pacchetto_errore": (
        'Package <span class="mono">%(nome)s</span> (%(registro)s): <span '
        'class="errore-riga">HTTP error %(status)s%(msg)s</span>'
    ),
    "html.k.nessun_repo": "No repos collected.",
    "html.k.ia_titolo": "Internet Archive",
    "html.k.ia_url": "(archive.org)",
    "html.k.ia_errore": (
        '<span class="errore-riga">'
        'search failed (HTTP %(status)s)</span>'
    ),
    "html.k.ia_inattesa": "unexpected response",
    "html.k.ia_item": "%(n)d items",
    "html.k.ia_top": "%(n)d items · top: “%(titolo)s” (%(data)s)",
    "html.k.nessuna_query": "No queries collected.",
    "html.k.ia_nota": (
        "Internet Archive results are full-text matches "
        "(not exact): many items may be content unrelated to the project."
    ),

    # ---------------------------------------------------------------- closing
    "html.footer.rate": (
        "GitHub rate limit (last call): %(remaining)s remaining of %(limit)s · Total HTTP calls: "
        "%(chiamate)s (including retry repetitions)"
    ),
    "html.footer.copia": (
        'Text copy saved to: <span class="mono">'
        '%(percorso)s</span>'
    ),
    "html.footer.firma": (
        "Report generated locally · read-only · no credentials shown · N47Lens %(versione)s"
    ),
    "html.head.titolo": "N47Lens — Report for %(data)s",
}
