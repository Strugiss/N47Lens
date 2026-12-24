# -*- coding: utf-8 -*-
"""Catalogo italiano del report testuale N47Lens (D-1: cataloghi Python).

`TESTI` contiene solo le stringhe utente di `report.py`; i valori dinamici
(nomi repo, status HTTP, messaggi delle API) restano dati e non si traducono.
Le chiavi sono condivise con `i18n/en.py`: ogni modifica va fatta su entrambi.
"""

TESTI: dict[str, str] = {
    # ---------------------------------------------------------------- testata
    "intestazione.titolo": "CHECK GITHUB — report di sola lettura (N47Lens)",
    "intestazione.data": "Data esecuzione: %(data)s (locale)",
    "intestazione.client": (
        "Client HTTP: %(client)s | Pausa tra chiamate: %(sleep).1fs | "
        "Timeout: %(timeout)ds | Retry: singolo su 429/5xx"
    ),
    "intestazione.token": (
        "Token: GITHUB_TOKEN presente (%(caratteri)d caratteri), "
        "GH_NOTIF_TOKEN %(notif)s. (valori mai stampati)"
    ),
    "intestazione.notif_presente": "presente (%(n)d caratteri)",
    "intestazione.notif_assente": "ASSENTE",

    # ---------------------------------------------------------------- chiusura
    "chiusura.rate_limit": (
        "Rate limit GitHub (ultima chiamata): %(remaining)s residui su %(limit)s"
    ),
    "chiusura.chiamate": (
        "Chiamate HTTP totali: %(n)d (incluse le ripetizioni da retry)"
    ),
    "chiusura.copia": "Copia del report salvata in: %(percorso)s",

    # ---------------------------------------------------------------- comune
    "comune.si": "si",
    "comune.no": "no",
    "comune.parziale": " (parziale, oltre 100)",
    "comune.nd": "n/d",
    "comune.non_raccolto": "   Non raccolto (raccolta non eseguita).",
    "comune.dati_non_raccolti": "   Dati non raccolti (raccolta non eseguita).",
    "durata.giorni": "%(n).1f giorni",

    # ---------------------------------------------------------------- esiti
    "esito.assente": "assente",
    "esito.risposta_inattesa": "risposta inattesa",
    "esito.nd": "n/d",

    # ---------------------------------------------------------------- A
    "a.titolo": "A) TRAFFICO REPO (%(n)d progetti)",
    "a.repo_errore": "   ERRORE: repo non leggibile (HTTP %(status)s)%(msg)s",
    "a.anagrafica": "   Stelle: %(stelle)s | Fork: %(fork)s | Watchers: %(watchers)s",
    "a.push": (
        "   Ultimo push: %(push)s | Creato: %(creato)s | Visibilita: %(visibilita)s | "
        "Archiviato: %(archiviato)s"
    ),
    "a.issue": "   Issue aperte: %(issue)d | PR aperte: %(pr)d%(parziale)s",
    "a.issue_errore": "   Issue/PR: non leggibili (HTTP %(status)s)%(msg)s",
    "a.release_nessuna": "   Release: nessuna",
    "a.release_n": "   Release: %(n)d",
    "a.release_voce": (
        "      - tag %(tag)s (%(data)s): %(asset)d asset, %(download)d download"
    ),
    "a.release_download": "   Download totali release: %(n)d",
    "a.release_errore": "   Release: non leggibili (HTTP %(status)s)%(msg)s",
    "a.views": "   Views 14gg: %(totali)s totali / %(unici)s unici",
    "a.views_errore": "   Views 14gg: non accessibili (HTTP %(status)s)%(msg)s",
    "a.clones": "   Clones 14gg: %(totali)s totali / %(unici)s unici",
    "a.clones_errore": "   Clones 14gg: non accessibili (HTTP %(status)s)%(msg)s",
    "a.commit": "   Ultimo commit: %(data)s | %(messaggio)s",
    "a.commit_errore": "   Ultimo commit: non leggibile (HTTP %(status)s)",

    # ---------------------------------------------------------------- B
    "b.titolo": "B) SOTTOMISSIONI (JOSS, pyOpenSci)",
    "b.caso": (
        "-- %(nome)s: %(org)s/%(repo)s#%(num)d (commenti nuovi dopo il %(soglia)s) --"
    ),
    "b.errore": "   ERRORE: issue non leggibile (HTTP %(status)s)%(msg)s",
    "b.label_nessuna": "nessuna",
    "b.titolo_issue": "   Titolo: %(titolo)s",
    "b.stato_label": "   Stato: %(stato)s | Label: %(label)s",
    "b.tempi": (
        "   Creato: %(creato)s | Aggiornato: %(aggiornato)s | "
        "Commenti totali: %(commenti)s"
    ),
    "b.commenti_nessuno": "   Commenti: nessuno",
    "b.commenti_ultimi": (
        "   Ultimi 3 commenti (dal piu recente, su %(n)d totali):"
    ),
    "b.commento_voce": "      - %(data)s | %(login)s | %(tronco)s%(nuovo)s",
    "b.nuovo": "  [NUOVO]",
    "b.commento_recente": "   Commento piu recente: %(login)s il %(data)s",
    "b.commenti_nuovi": (
        "   Commenti con data dal %(dal)s in poi (cioe' dopo il %(soglia)s): %(n)d"
    ),
    "b.commenti_errore": "   Commenti non leggibili (HTTP %(status)s)%(msg)s",

    # ---------------------------------------------------------------- C
    "c.titolo": "C) MENZIONI (search API; esclusi i repo di Strugiss)",
    "c.termine": "-- Termine: %(termine)s --",
    "c.errore": "   Ricerca '%(suffisso)s' non riuscita (HTTP %(status)s)%(msg)s",
    "c.risultati": (
        "   Risultati totali (issue+PR): %(totale)d | "
        "esterni ai repo Strugiss: %(esterni)d"
    ),
    "c.nessun_esterno": "   Nessun risultato esterno.",
    "c.voce": (
        "      - [%(fn)s] %(tipo)s #%(num)s: %(titolo)s | stato=%(stato)s | "
        "agg. %(data)s"
    ),
    "c.altri": "      ... e altri %(n)d risultati esterni",

    # ---------------------------------------------------------------- D
    "d.titolo": "D) CI / ACTIONS (ultimi 2 run per ogni workflow)",
    "d.nessun_workflow": "   Nessun workflow.",
    "d.actions_404": (
        "   Nessuna Actions/workflow (HTTP 404 - forse repo senza Actions o senza accesso)."
    ),
    "d.workflow_errore": "   Workflow non leggibili (HTTP %(status)s)%(msg)s",
    "d.workflow": "   Workflow: %(nome)s (%(path)s)%(stato)s",
    "d.workflow_stato": " [stato: %(stato)s]",
    "d.nessun_run": "      Nessun run.",
    "d.run_errore": "      Run non leggibili (HTTP %(status)s)%(msg)s",
    "d.run": (
        "      - run #%(numero)s | %(nome)s | branch %(branch)s | "
        "%(conclusione)s | %(data)s"
    ),
    "d.nessun_job": "        nessun job marcato failure nei dettagli",
    "d.jobs_errore": "        jobs non leggibili (HTTP %(status)s)%(msg)s",
    "d.job": "        job fallito: %(nome)s | step: %(step)s",
    "d.log_limite": "        log non scaricato (limite %(n)d raggiunto)",
    "d.primo_errore": "        primo errore: %(errore)s",
    "d.log_errore": "        log non disponibile (HTTP %(status)s)%(msg)s",

    # ---------------------------------------------------------------- E
    "e.titolo": "E) NOTIFICHE (token GH_NOTIF_TOKEN)",
    "e.token_assente": (
        "   GH_NOTIF_TOKEN ASSENTE nel file .env -> sezione non eseguibile."
    ),
    "e.risposta_inattesa": "   NOTIFICHE: risposta inattesa dal server.",
    "e.non_accessibile": "   NOTIFICHE: non accessibile (HTTP %(status)d)%(msg)s",
    "e.permesso": (
        "   Il token esiste ma non ha permesso 'Notifications' (o e' scaduto)."
    ),
    "e.errore": "   NOTIFICHE: errore (HTTP %(status)s)%(msg)s",
    "e.ok": "   Accesso OK (HTTP 200). Notifiche restituite: %(n)d",
    "e.voce": "   - [%(stato)s] %(tipo)s | %(titolo)s | %(repo)s | %(data)s",
    "e.non_lette": "   Non lette: %(n)d / %(totale)d",

    # ---------------------------------------------------------------- F
    "f.titolo": "F) SINTESI",
    "f.stelle": "   Stelle totali (%(repo)d repo): %(n)d",
    "f.fork": "   Fork totali: %(n)d",
    "f.download": "   Download totali release: %(n)d",
    "f.issue": "   Issue aperte: %(issue)d | PR aperte: %(pr)d",
    "f.notifiche": (
        "   Notifiche: %(totali)d totali, %(unread)d non lette (accesso: %(esito)s)"
    ),
    "f.richiede_azione": "   RICHIEDE AZIONE?",
    "f.azione_si": "   - SI: %(azione)s",
    "f.azione_no": "   - NO: nessuna azione richiesta.",

    # ---------------------------------------------------------------- G
    "g.titolo": "G) ZENODO (record pubblici, senza token)",
    "g.record": "-- %(nome)s (zenodo.%(rid)s) --",
    "g.errore": "   ERRORE (HTTP %(status)s)%(msg)s",
    "g.titolo_record": "   Titolo: %(titolo)s",
    "g.pubblicato": (
        "   Pubblicato: %(data)s | Versione: %(versione)s | DOI: 10.5281/zenodo.%(rid)s"
    ),
    "g.statistiche": (
        "   Views: %(views)s (%(uniche)s uniche) | Download: %(download)s (%(unici)s unici)"
    ),
    "g.totale": (
        "   TOTALE Zenodo (%(n)d record): %(download)d download complessivi | "
        "%(views)d views (%(uniche)d uniche)"
    ),

    # ---------------------------------------------------------------- H
    "h.titolo": "H) PYPI (pacchetto %(pacchetto)s)",
    "h.titolo_multi": "H) PYPI (%(n)d pacchetti)",
    "h.nessun_pacchetto": "   Nessun pacchetto PyPI configurato.",
    "h.recenti_non_raccolti": (
        "   Download recenti: non raccolti (raccolta non eseguita)."
    ),
    "h.retry": (
        "   %(nome)s non disponibile (HTTP %(status)s): 1 retry dopo "
        "%(secondi)d secondi..."
    ),
    "h.nome_recenti": "Statistiche 'recent'",
    "h.nome_complessivo": "Totale complessivo",
    "h.recenti": (
        "   Download recenti: ultimo giorno %(giorno)s | ultima settimana %(settimana)s | "
        "ultimo mese %(mese)s"
    ),
    "h.recenti_rate": (
        "   Download recenti: rate-limited, riprovare dopo (HTTP %(status)s)"
    ),
    "h.complessivo_non_raccolto": (
        "   Totale complessivo: non raccolto (raccolta non eseguita)."
    ),
    "h.complessivo": (
        "   Totale complessivo (senza mirror): %(n)d download (%(intervallo)s)"
    ),
    "h.intervallo": "dal %(min)s al %(max)s",
    "h.intervallo_ignoto": "intervallo ignoto",
    "h.complessivo_rate": (
        "   Totale complessivo: rate-limited, riprovare dopo (HTTP %(status)s)"
    ),
    "h.meta_non_raccolta": (
        "   Versione attuale: non raccolta (raccolta non eseguita)."
    ),
    "h.meta": (
        "   Versione attuale: %(versione)s | requires_python: %(python)s | "
        "upload: %(upload)s"
    ),
    "h.meta_errore": "   Versione attuale: non leggibile (HTTP %(status)s)%(msg)s",

    # ---------------------------------------------------------------- I
    "i.titolo": "I) CITAZIONI (OpenAlex)",
    "i.autore_non_raccolto": (
        "   Autore: non disponibile (raccolta non eseguita)."
    ),
    "i.autore": "   Autore (ORCID %(orcid)s): %(nome)s",
    "i.lavori": "   Lavori: %(lavori)s | Citazioni totali: %(citazioni)s",
    "i.autore_assente": (
        "   Autore ORCID %(orcid)s: nessun profilo OpenAlex trovato"
    ),
    "i.autore_errore": "   Autore: non disponibile (HTTP %(status)s)%(msg)s",
    "i.doi_titolo": (
        "   DOI dei record Zenodo su OpenAlex (solo quelli trovati):"
    ),
    "i.doi_assente": "      - %(doi)s (%(nome)s): non ancora indicizzato",
    "i.doi_errore": "      - %(doi)s (%(nome)s): errore (HTTP %(status)s)%(msg)s",
    "i.doi": (
        "      - %(doi)s (%(nome)s): %(titolo)s | anno %(anno)s | "
        "citazioni %(citazioni)s"
    ),
    "i.record": (
        "   Record indicizzati: %(trovati)d su %(totali)d | "
        "citazioni complessive: %(citazioni)d"
    ),

    # ---------------------------------------------------------------- J
    "j.titolo": "J) CHAOSS-LITE (bus factor, frequenza release, tempi issue)",
    "j.bf_errore": "   Bus factor: non leggibile (HTTP %(status)s)%(msg)s",
    "j.bf": (
        "   Bus factor grezzo: %(n)d contributor%(parziale)s | top: %(login)s "
        "(%(commit)d commit, %(quota).1f%% del totale)"
    ),
    "j.bf_nd": "   Bus factor: n/d (nessun contributor)",
    "j.frequenza": (
        "   Frequenza release: %(n)d release | intervallo medio %(media).1f giorni "
        "(min %(min).1f, max %(max).1f)"
    ),
    "j.frequenza_nd": "   Frequenza release: n/d (%(n)d release)",
    "j.issue_errore": "   Issue: non leggibili (HTTP %(status)s)%(msg)s",
    "j.issue_nd": "   Issue: n/d (nessuna issue)",
    "j.issue": (
        "   Issue: %(totali)d totali (%(chiuse)d chiuse, closure ratio "
        "%(ratio).0f%%)%(parziale)s"
    ),
    "j.tempo": (
        "   Tempo mediano prima risposta (campione %(campione)d issue): %(tempo)s"
    ),
    "j.tempo_nd": (
        "   Tempo mediano prima risposta: n/d (nessun commento di altri utenti nel campione)"
    ),
    "j.senza": (
        "   Issue senza risposta nel campione: %(senza)d su %(campione)d"
    ),
    "j.prima": (
        "   Prima issue (piu vecchia): #%(num)s del %(data)s '%(titolo)s' -> "
        "prima risposta in %(tempo)s"
    ),
    "j.prima_nd": (
        "   Prima issue (piu vecchia): #%(num)s del %(data)s '%(titolo)s' -> "
        "prima risposta n/d"
    ),

    # ---------------------------------------------------------------- K
    "k.titolo": (
        "K) MENZIONI ESTERNE (Hacker News, Ecosyste.ms, Internet Archive)"
    ),
    "k.hn": "-- Hacker News (hn.algolia.com) --",
    "k.hn_ricerche": (
        "   Ricerche: %(n)d (%(termini)d termini + link ai repo) | "
        "hit rilevanti (dedup): %(rilevanti)d"
    ),
    "k.hn_errore": (
        '   Ricerca "%(etichetta)s" non riuscita (HTTP %(status)s)%(msg)s'
    ),
    "k.hn_inattesa": '   Ricerca "%(etichetta)s": risposta inattesa',
    "k.hn_hit": '   - "%(etichetta)s": %(n)d hit',
    "k.hn_top": (
        '   - "%(etichetta)s": %(n)d hit | top: "%(titolo)s" (%(data)s, '
        "%(punti)s punti, %(commenti)s commenti)"
    ),
    "k.hn_top_coda": (
        '      top: "%(titolo)s" (%(data)s, %(punti)s punti, %(commenti)s commenti)'
    ),
    "k.hn_link_errore": (
        "   Ricerca link ai repo (github.com/%(owner)s) non riuscita "
        "(HTTP %(status)s)%(msg)s"
    ),
    "k.hn_link_inattesa": (
        "   Ricerca link ai repo (github.com/%(owner)s): risposta inattesa"
    ),
    "k.hn_link": "   Link ai repo (github.com/%(owner)s): %(n)d hit",
    "k.eco": "-- Ecosyste.ms (repos.ecosyste.ms, packages.ecosyste.ms) --",
    "k.eco_404": "   %(nome)s: non indicizzato (HTTP 404)",
    "k.eco_errore": "   %(nome)s: errore HTTP %(status)s%(msg)s",
    "k.eco_repo": (
        "   %(nome)s: %(stelle)s stelle | %(fork)s fork | %(issue)s issue | "
        "licenza %(licenza)s | sinc. %(data)s"
    ),
    "k.eco_pkg_404": (
        "   Pacchetto %(nome)s (%(registro)s): non indicizzato (HTTP 404)"
    ),
    "k.eco_pkg_errore": (
        "   Pacchetto %(nome)s (%(registro)s): errore HTTP %(status)s%(msg)s"
    ),
    "k.eco_pkg_non_configurato": "   Pacchetto PyPI: non configurato.",
    "k.eco_pkg": (
        "   Pacchetto %(nome)s (%(registro)s): %(versione)s del %(data)s | "
        "%(versioni)s versioni | dipendenti: %(pacchetti)s pacchetti / %(repo)s repo"
    ),
    "k.ia": "-- Internet Archive (archive.org) --",
    "k.ia_errore": "   %(etichetta)s: ricerca non riuscita (HTTP %(status)s)",
    "k.ia_inattesa": (
        "   %(etichetta)s: risposta inattesa (archivio non disponibile per la query)"
    ),
    "k.ia_item": "   %(etichetta)s: %(n)d item",
    "k.ia_top": '   %(etichetta)s: %(n)d item | top: "%(titolo)s" (%(data)s)',
    "k.ia_top_coda": '      top: "%(titolo)s" (%(data)s)',
    "k.ia_nota": (
        "   Nota: i risultati Internet Archive sono match full-text (non esatto)."
    ),

    # ---------------------------------------------------------------- azioni
    "azione.commenti_nuovi": (
        "%(nome)s #%(num)d: %(nuovi)d commenti nuovi dopo il %(soglia)s"
    ),
    "azione.ci_falliti": "CI: %(n)d run falliti (%(lista)s)",
    "azione.notif_token_mancante": "GH_NOTIF_TOKEN mancante nel .env",
    "azione.notifiche_non_accessibili": (
        "Notifiche: GH_NOTIF_TOKEN non accessibile (HTTP %(status)d)"
    ),
    "azione.notifiche_non_lette": "Notifiche non lette: %(n)d",
}

# Catalogo del report HTML (F3): stesse chiavi in i18n/en.py, allineamento
# verificato da Test/test_i18n.py. I template possono contenere markup; i
# parametri dinamici vengono escapati da `t_html`.
HTML: dict[str, str] = {
    # ---------------------------------------------------------------- testata
    "html.brand": "N47Lens",
    "html.sigillo": "report di sola lettura",

    # ---------------------------------------------------------------- hero
    "html.hero.titolo": "Report di monitoraggio pubblicazioni",
    "html.hero.fonti": ("GitHub · JOSS/pyOpenSci · Zenodo · PyPI · OpenAlex · CHAOSS · "
                        "Hacker News · Ecosyste.ms · Internet Archive"),
    "html.hero.esecuzione": "Esecuzione:",
    "html.hero.durata": "Durata:",
    "html.hero.versione": "Versione:",
    "html.hero.client": "Client:",
    "html.hero.chiamate": "Chiamate HTTP:",
    "html.hero.locale": "(locale)",
    "html.nd": "n/d",

    # ---------------------------------------------------------------- azioni
    "html.azione.titolo_no": "Richiede azione? No — nessuna azione richiesta",
    "html.azione.titolo_si": "Richiede azione? Sì — %(n)d voci",
    "html.azione.tooltip": "Richiede azione",
    "html.azione.nota": ("Le voci sopra sono informative: nessuna modifica viene fatta "
                         "automaticamente da questo report."),

    # ---------------------------------------------------------------- KPI
    "html.kpi.stelle": "stelle (%(n)d repo)",
    "html.kpi.fork": "fork",
    "html.kpi.download_release": "download release GitHub",
    "html.kpi.download_pypi": "download PyPI complessivi",
    "html.kpi.download_zenodo": "download Zenodo",
    "html.kpi.notifiche": "notifiche GitHub",
    "html.kpi.rate": "rate limit GitHub",
    "html.kpi.stelle_totali": "stelle totali",
    "html.kpi.issue_pr": "issue aperte / PR",
    "html.kpi.notifiche_lab": "notifiche",
    "html.kpi.citazioni": "citazioni OpenAlex",
    "html.kpi.issue_pr_n": "issue aperte · %(n)d PR",
    "html.kpi.notifiche_n": "notifiche · %(n)d non lette",

    # ---------------------------------------------------------------- indice
    "html.indice.titolo": "Indice — clicca una sezione",
    "html.sezione.a.indice": "Traffico repo",
    "html.sezione.b.indice": "Sottomissioni",
    "html.sezione.c.indice": "Menzioni GitHub",
    "html.sezione.d.indice": "CI / Actions",
    "html.sezione.e.indice": "Notifiche",
    "html.sezione.f.indice": "Sintesi",
    "html.sezione.g.indice": "Zenodo",
    "html.sezione.h.indice": "PyPI",
    "html.sezione.i.indice": "Citazioni",
    "html.sezione.j.indice": "CHAOSS-lite",
    "html.sezione.k.indice": "Menzioni esterne",

    # ---------------------------------------------------------------- sezioni
    "html.sezione.a.titolo": "Traffico repo — %(n)d progetti",
    "html.sezione.b.titolo": "Sottomissioni — JOSS, pyOpenSci",
    "html.sezione.c.titolo": "Menzioni GitHub — search API",
    "html.sezione.d.titolo": "CI / Actions — ultimi 2 run per workflow",
    "html.sezione.e.titolo": "Notifiche GitHub",
    "html.sezione.f.titolo": "Sintesi",
    "html.sezione.g.titolo": "Zenodo — record pubblici",
    "html.sezione.h.titolo": "PyPI — pacchetto %(pacchetto)s",
    "html.sezione.i.titolo": "Citazioni — OpenAlex",
    "html.sezione.j.titolo": "CHAOSS-lite — bus factor, release, tempi issue",
    "html.sezione.k.titolo": (
        "Menzioni esterne — Hacker News, Ecosyste.ms, Internet Archive"
    ),

    # ---------------------------------------------------------------- stati
    "html.stato.non_raccolta": "non raccolta",
    "html.stato.rate_limit": "rate limit",
    "html.stato.errore_http": "errore (HTTP %(status)s)",
    "html.stato.parziale": "parziale",
    "html.stato.non_indicizzato": "non indicizzato",
    "html.stato.ok": "OK",
    "html.stato.non_lette": "%(n)d non lette",
    "html.stato.token_assente": "token assente",
    "html.stato.risposta_inattesa": "risposta inattesa",
    "html.stato.errore_n": "errore %(n)d",
    "html.stato.rate_limit_429": "rate limit 429",
    "html.stato.azioni_n": "%(n)d azioni",
    "html.stato.nessuna_azione": "nessuna azione",

    # ---------------------------------------------------------------- A
    "html.a.tabella.repo": "Repo",
    "html.a.tabella.stelle": "Stelle",
    "html.a.tabella.fork": "Fork",
    "html.a.tabella.issue": "Issue",
    "html.a.tabella.pr": "PR",
    "html.a.tabella.views": "Views 14gg",
    "html.a.tabella.clones": "Clones 14gg",
    "html.a.tabella.release": "Release",
    "html.a.tabella.push": "Ultimo push",
    "html.a.release_n": "%(n)d release",
    "html.a.release_tag": "%(tag)s (%(data)s)",
    "html.a.release_coda": ", ...",
    "html.a.release_download": " · download: %(n)d",
    "html.a.release_nessuna": "nessuna release",
    "html.a.release_errore": (
        '<span class="errore-riga">release non leggibili (HTTP %(status)s)</span>'
    ),
    "html.a.commit": "%(data)s — «%(messaggio)s»",
    "html.a.commit_nessuno": "nessun commit",
    "html.a.commit_errore": (
        '<span class="errore-riga">non leggibile (HTTP %(status)s)</span>'
    ),
    "html.a.ultimo_commit": " · ultimo commit: ",
    "html.a.dettaglio": "Dettaglio release e ultimo commit (%(n)d repo)",
    "html.a.nota": (
        "Views e Clones sono «totali / unici» negli ultimi 14 "
        "giorni. Le colonne vuote contano 0, non «dato mancante»."
    ),
    "html.a.nessun_repo": "Nessun repo in raccolta.",

    # ---------------------------------------------------------------- B
    "html.b.stato_aperta": "aperta · in attesa",
    "html.b.stato_rifiutata": "chiusa · rifiutata",
    "html.b.stato_chiusa": "chiusa",
    "html.b.errore_issue": (
        '<p class="errore-riga" style="margin:0">Issue non leggibile '
        '(HTTP %(status)s)%(msg)s</p>'
    ),
    "html.b.label_nessuna": "nessuna",
    "html.b.meta": (
        "Titolo: «%(titolo)s» · Creato %(creato)s · "
        "Aggiornato %(aggiornato)s · Commenti: %(commenti)s · Label: %(label)s"
    ),
    "html.b.commenti_nessuno": "Commenti: nessuno.",
    "html.b.nuovo": "NUOVO",
    "html.b.commenti_soglia": (
        "Commenti nuovi dopo la soglia (%(soglia)s): <b>%(nuovi)s</b>."
    ),
    "html.b.commenti_errore": "Commenti non leggibili (HTTP %(status)s)%(msg)s",
    "html.b.nessun_caso": "Nessun caso di sottomissione in raccolta.",

    # ---------------------------------------------------------------- C
    "html.c.tabella.termine": "Termine",
    "html.c.tabella.risultati": "Risultati",
    "html.c.tabella.esterni": "Esterni",
    "html.c.tabella.nota": "Nota",
    "html.c.nessuna_ricerca": "Nessuna ricerca eseguita.",
    "html.c.nota_errore": (
        '<span class="errore-riga">ricerca non riuscita '
        '(HTTP %(status)s)</span>'
    ),
    "html.c.nota_fallita": "ricerca non riuscita",
    "html.c.nota_nessun_esterno": "nessun risultato esterno",
    "html.c.nota_mostrati": "%(n)d mostrati",
    "html.c.nota_altri": " · altri %(n)d non mostrati",

    # ---------------------------------------------------------------- D
    "html.d.tabella.repo": "Repo",
    "html.d.tabella.workflow": "Workflow",
    "html.d.tabella.run": "Run",
    "html.d.tabella.esito": "Esito",
    "html.d.tabella.data": "Data",
    "html.d.nessun_workflow": "nessun workflow",
    "html.d.nessuna_actions": "nessuna Actions (404)",
    "html.d.errore_http": "errore (HTTP %(status)s)",
    "html.d.nessun_run": "nessun run",
    "html.d.run_non_leggibili": "run non leggibili (HTTP %(status)s)",
    "html.d.successo": "successo",
    "html.d.fallito": "fallito",
    "html.d.nessun_job": (
        "%(nome)s: nessun job marcato failure nei dettagli del run #%(num)s."
    ),
    "html.d.jobs_non_leggibili": (
        "%(nome)s run #%(num)s: jobs non leggibili (HTTP %(status)s)%(msg)s"
    ),
    "html.d.job_fallito": "Job fallito %(nome)s | step: %(step)s",
    "html.d.log_limite": " — log non scaricato (limite %(n)d raggiunto)",
    "html.d.primo_errore": " — primo errore: %(errore)s",
    "html.d.log_non_disponibile": " — log non disponibile (HTTP %(status)s)%(msg)s",
    "html.d.nessun_workflow_raccolta": "Nessun workflow in raccolta.",

    # ---------------------------------------------------------------- E
    "html.comune.non_eseguita": "Raccolta non eseguita.",
    "html.e.token_titolo": "Notifiche non eseguibili (token assente)",
    "html.e.token_corpo": (
        '<p style="margin:0">GH_NOTIF_TOKEN assente nel file '
        '<span class="mono">.env</span>: la sezione non è eseguibile.</p>'
    ),
    "html.e.token_istruzioni": (
        '<p class="nota">Cosa fare: creare '
        '<span class="mono">GH_NOTIF_TOKEN</span> con '
        'il permesso «Notifications» e aggiornare il file '
        '<span class="mono">.env</span>. '
        'Nessun token viene mai mostrato in questo report.</p>'
    ),
    "html.e.inattesa_titolo": "Notifiche: risposta inattesa dal server",
    "html.e.inattesa_corpo": (
        '<p style="margin:0">Il server ha risposto in un formato non previsto: '
        'riprovare al prossimo run.</p>'
    ),
    "html.e.permesso_titolo": "Notifiche non accessibili (HTTP %(status)d)",
    "html.e.permesso_corpo": (
        '<p style="margin:0">Il token esiste ma non ha il permesso '
        '<span class="mono">Notifications</span> (oppure è scaduto).</p>'
    ),
    "html.e.permesso_istruzioni": (
        '<p class="nota">Cosa fare: rigenerare '
        '<span class="mono">GH_NOTIF_TOKEN'
        '</span> con il permesso «Notifications» fra i permessi del token '
        'e aggiornare il file <span class="mono">.env</span>. '
        'Nessun token viene mai mostrato in questo report.</p>'
    ),
    "html.e.errore_titolo": "Notifiche: errore (HTTP %(status)s)%(msg)s",
    "html.e.errore_corpo": (
        '<p style="margin:0">Errore non legato ai permessi: riprovare al '
        'prossimo run.</p>'
    ),
    "html.e.accesso_ok_nessuna": "Accesso OK (HTTP 200). Nessuna notifica.",
    "html.e.non_lette": "Non lette: <b>%(n)d</b> / %(totale)d.",

    # ---------------------------------------------------------------- G
    "html.g.tabella.record": "Record",
    "html.g.tabella.doi": "DOI",
    "html.g.tabella.pubblicato": "Pubblicato",
    "html.g.tabella.views": "Views",
    "html.g.tabella.download": "Download",
    "html.g.totale": "Totale: %(download)s download · %(views)s views (%(uniche)s uniche)",

    # ---------------------------------------------------------------- H
    "html.h.recenti_non_raccolti": "Download recenti: non raccolti.",
    "html.h.recenti": (
        "Download recenti: ultimo giorno <b>%(giorno)s</b> · "
        "ultima settimana <b>%(settimana)s</b> · ultimo mese <b>%(mese)s</b>."
    ),
    "html.h.nome_recenti": "Statistiche «recent»",
    "html.h.complessivo_non_raccolto": "Totale complessivo: non raccolto.",
    "html.h.complessivo_etichetta": "Totale complessivo (senza mirror):",
    "html.h.complessivo_valore": '<span class="mono">%(totale)s download</span> %(intervallo)s.',
    "html.h.intervallo": "dal %(min)s al %(max)s",
    "html.h.intervallo_ignoto": "intervallo ignoto",
    "html.h.nome_complessivo": "Totale complessivo",
    "html.h.meta_non_raccolta": "Versione attuale: non raccolta.",
    "html.h.non_configurato": "Nessun pacchetto PyPI configurato.",
    "html.h.meta_etichetta": "Versione attuale:",
    "html.h.meta_valore": (
        '<span class="mono">%(versione)s</span> · requires_python '
        '<span class="mono">%(python)s</span> · upload %(upload)s.'
    ),
    "html.h.meta_errore": "Versione attuale: non leggibile (HTTP %(status)s)%(msg)s",
    "html.h.titolo_card": 'PyPI — pacchetto <span class="mono">%(pacchetto)s</span>',
    "html.h.pypi_429_retry": (
        "%(nome)s non disponibile (HTTP 429): PyPI ha risposto rate-limited, "
        "1 retry dopo %(secondi)d secondi senza successo: riprovare più tardi."
    ),
    "html.h.pypi_429": (
        "%(nome)s non disponibile (HTTP 429): PyPI ha risposto rate-limited: "
        "riprovare più tardi."
    ),
    "html.h.pypi_errore": "%(nome)s non disponibile (HTTP %(status)s)%(msg)s",

    # ---------------------------------------------------------------- I
    "html.i.tabella.doi": "DOI Zenodo",
    "html.i.tabella.lavoro": "Lavoro",
    "html.i.tabella.anno": "Anno",
    "html.i.tabella.citazioni": "Citazioni",
    "html.i.errore_http": "errore (HTTP %(status)s)",
    "html.i.autore_non_disponibile": (
        "Autore: non disponibile (raccolta non eseguita)."
    ),
    "html.i.autore": (
        "Autore (ORCID %(orcid)s): %(nome)s · lavori: %(lavori)s · citazioni: %(citazioni)s."
    ),
    "html.i.autore_non_trovato": (
        "Profilo autore OpenAlex per l'ORCID %(orcid)s: non ancora trovato "
        "(nessun allarme: è normale per ORCID nuovi)."
    ),
    "html.i.autore_errore": "Autore: non disponibile (HTTP %(status)s)%(msg)s",
    "html.i.totale": (
        "Record indicizzati: %(trovati)s su %(totali)s · citazioni complessive: "
        "%(citazioni)s"
    ),

    # ---------------------------------------------------------------- J
    "html.j.tabella.repo": "Repo",
    "html.j.tabella.bus_factor": "Bus factor",
    "html.j.tabella.frequenza": "Frequenza release",
    "html.j.tabella.issue": "Issue",
    "html.j.nota": (
        "«Bus factor 1» significa: tutto il progetto si regge su "
        "una persona sola. È il valore atteso per un laboratorio individuale; "
        "nessun allarme."
    ),
    "html.j.bus_errore": (
        '<span class="errore-riga">non leggibile (HTTP %(status)s)</span>'
    ),
    "html.j.bus_parziale": " (parziale, oltre 100)",
    "html.j.bus": (
        "%(n)s contributor%(plurale)s%(parziale)s (%(top)s, %(quota).0f%%)"
    ),
    "html.j.bus_nd": "n/d (nessun contributor)",
    "html.j.frequenza": "%(n)d release · media %(media).1f giorni",
    "html.j.frequenza_nd": "n/d (%(n)d release)",
    "html.j.issue_errore": (
        '<span class="errore-riga">non leggibili (HTTP %(status)s)</span>'
    ),
    "html.j.issue_nd": "n/d (nessuna issue)",
    "html.j.issue": (
        "%(totali)d totali (%(chiuse)d chiuse, closure ratio %(ratio).0f%%)%(parziale)s"
    ),
    "html.j.tempo": (
        "tempo mediano prima risposta: %(tempo)s (campione %(campione)d issue)"
    ),
    "html.j.tempo_nd": (
        "tempo mediano prima risposta: n/d (campione %(campione)d)"
    ),
    "html.j.senza": "senza risposta: %(senza)d su %(campione)d",
    "html.j.prima": "prima issue #%(num)s del %(data)s: «%(titolo)s»",

    # ---------------------------------------------------------------- K
    "html.k.hn_titolo": "Hacker News",
    "html.k.hn_url": "(hn.algolia.com)",
    "html.k.non_raccolto": "Non raccolto (raccolta non eseguita).",
    "html.k.hn_riepilogo": (
        "%(n)d ricerche (%(termini)d termini + link ai repo) · hit "
        "rilevanti dopo precisione e dedup: <b>%(rilevanti)s</b>."
    ),
    "html.k.hn_nessuna": (
        "Nessuna menzione trovata: atteso per un laboratorio "
        "nuovo; nessuna azione."
    ),
    "html.k.voce_errore": (
        '<span class="errore-riga">ricerca non '
        'riuscita (HTTP %(status)s)</span>'
    ),
    "html.k.voce_inattesa": (
        '<span class="errore-riga">risposta '
        'inattesa</span>'
    ),
    "html.k.voce_hit": "%(n)d hit",
    "html.k.voce_top": (
        "%(n)d hit · top: «%(titolo)s» (%(data)s, %(punti)s punti, "
        "%(commenti)s commenti)"
    ),
    "html.k.eco_titolo": "Ecosyste.ms",
    "html.k.eco_url": "(repos.ecosyste.ms, packages.ecosyste.ms)",
    "html.k.eco_errore_vista": (
        '<span class="errore-riga">'
        'errore (nessuna vista)</span>'
    ),
    "html.k.eco_non_indicizzato": (
        '<span class="badge '
        'b-neutro">non indicizzato (404)</span>'
    ),
    "html.k.eco_informativo": (
        " — informativo, non è "
        "un errore."
    ),
    "html.k.eco_errore": (
        '<span class="errore-riga">'
        'errore HTTP %(status)s%(msg)s</span>'
    ),
    "html.k.eco_repo": (
        "%(stelle)s stelle · %(fork)s fork · %(issue)s issue · "
        "licenza %(licenza)s · sinc. %(data)s"
    ),
    "html.k.pacchetto": (
        'Pacchetto <span class="mono">%(nome)s</span> (%(registro)s): %(versione)s del %(data)s · '
        '%(versioni)s versioni · dipendenti: %(pacchetti)s pacchetti / %(repo)s repo'
    ),
    "html.k.pacchetto_404": (
        'Pacchetto <span class="mono">%(nome)s</span> (%(registro)s): <span '
        'class="badge b-neutro">non indicizzato (404)</span> — '
        'informativo.'
    ),
    "html.k.pacchetto_errore": (
        'Pacchetto <span class="mono">%(nome)s</span> (%(registro)s): <span '
        'class="errore-riga">errore HTTP %(status)s%(msg)s</span>'
    ),
    "html.k.nessun_repo": "Nessun repo in raccolta.",
    "html.k.ia_titolo": "Internet Archive",
    "html.k.ia_url": "(archive.org)",
    "html.k.ia_errore": (
        '<span class="errore-riga">'
        'ricerca non riuscita (HTTP %(status)s)</span>'
    ),
    "html.k.ia_inattesa": "risposta inattesa",
    "html.k.ia_item": "%(n)d item",
    "html.k.ia_top": "%(n)d item · top: «%(titolo)s» (%(data)s)",
    "html.k.nessuna_query": "Nessuna query in raccolta.",
    "html.k.ia_nota": (
        "I risultati Internet Archive sono match full-text "
        "(non esatto): molti item possono essere contenuti estranei al progetto."
    ),

    # ---------------------------------------------------------------- chiusura
    "html.footer.rate": (
        "Rate limit GitHub (ultima chiamata): %(remaining)s residui su %(limit)s · Chiamate HTTP "
        "totali: %(chiamate)s (incluse le ripetizioni da retry)"
    ),
    "html.footer.copia": (
        'Copia testuale salvata in: <span class="mono">'
        '%(percorso)s</span>'
    ),
    "html.footer.firma": (
        "Report generato localmente · sola lettura · nessuna "
        "credenziale mostrata · N47Lens %(versione)s"
    ),
    "html.head.titolo": "N47Lens — Report del %(data)s",
}
