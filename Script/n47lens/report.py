# -*- coding: utf-8 -*-
"""Rendering del report PublishMonitor (F1), prima parte: Writer, ReportData, sezioni A-C.

Zero chiamate HTTP: il modulo importa solo dataclass delle viste, core.Contatori e
stdlib; produce testo con il doppio output video+file del monolite. I testi delle
sezioni A (traffico repo), B (sottomissioni JOSS/pyOpenSci) e C (menzioni) sono
copiati 1:1 dalle stampe del monolite Archivio\\PublishMonitor_v3_20260916.py. I campi delle sezioni
D-J restano pronti per la seconda parte.

All'import viene riconfigurato sys.stdout in utf-8 con errors="replace": replica
il blocco del monolite (righe 17-20) ed evita UnicodeEncodeError su console
Windows cp1252 (es. emoji nei commenti JOSS). Il file resta utf-8 come prima.
"""

import datetime
import sys
from dataclasses import dataclass, field

from .archive_api import ArchiveReportVista
from .core import Contatori
from .ecosystems_api import EcosystemsReportVista
from .github_api import (CommitVista, IssueAperteVista, MenzioniVista,
                         NotificheVista, ReleaseVista, RepoVista,
                         SottomissioneVista, TrafficoVista)
from .hn_api import HnReportVista
from .openalex_api import OpenAlexVista
from .pypi_api import PypiMetaVista, PypiOverallVista, PypiRecentVista
from .zenodo_api import ZenodoReportVista

try:
    reconfigure = getattr(sys.stdout, "reconfigure", None)
    if reconfigure is not None:
        reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


class Writer:
    """Doppio output video+file (ex classe Out del monolite): p(s) stampa e scrive."""

    def __init__(self, path):
        self.path = path
        self.f = open(path, "w", encoding="utf-8", errors="replace")

    def p(self, s=""):
        text = str(s)
        print(text)
        self.f.write(text + "\n")

    def close(self):
        self.f.close()


@dataclass
class RepoTrafficoVista:
    """Aggregato per repo della sezione A: nome piu' le viste di github_api."""

    nome: str
    anagrafica: RepoVista
    issue: IssueAperteVista
    release: ReleaseVista
    views: TrafficoVista
    clones: TrafficoVista
    commit: CommitVista


@dataclass
class SottomissioneCasoVista:
    """Caso JOSS/pyOpenSci (da config.CASI_SOTTOMISSIONE) con la vista della issue."""

    nome: str
    org: str
    repo: str
    num: int
    soglia: str
    vista: SottomissioneVista


@dataclass
class ReportData:
    """Contratto d'ingresso del rendering: viste A-J, azioni, contatori e meta.

    Sezioni A-C (prima parte): repos, sottomissioni, menzioni.
    Sezioni D-J (seconda parte): campi con default None.
    """

    repos: list[RepoTrafficoVista]
    sottomissioni: list[SottomissioneCasoVista]
    menzioni: list[MenzioniVista]
    ci: list | None = None
    notifiche: NotificheVista | None = None
    statistiche: dict | None = None
    esito_notifiche: str | None = None
    zenodo: ZenodoReportVista | None = None
    pypi_recenti: PypiRecentVista | None = None
    pypi_complessivo: PypiOverallVista | None = None
    pypi_meta: PypiMetaVista | None = None
    openalex: OpenAlexVista | None = None
    chaoss: list | None = None
    hn: HnReportVista | None = None
    ecosystems: EcosystemsReportVista | None = None
    archive: ArchiveReportVista | None = None
    azioni: list[str] = field(default_factory=list)
    contatori: Contatori | None = None
    avvio: datetime.datetime | None = None
    durata_sec: float | None = None
    token_caratteri: int | None = None
    notif_token_caratteri: int | None = None
    client_usato: str | None = None
    versione: str | None = None


def fmt_date(s):
    if not s:
        return "-"
    try:
        d = datetime.datetime.fromisoformat(str(s).replace("Z", "+00:00"))
        return d.strftime("%Y-%m-%d %H:%M UTC")
    except Exception:
        return str(s)


def data_solo(s):
    if not s:
        return "-"
    return str(s)[:10]


def fmt_durata(sec):
    if sec is None:
        return "n/d"
    if sec < 90 * 60:
        return "%.0f min" % (sec / 60.0)
    if sec < 48 * 3600:
        return "%.1f h" % (sec / 3600.0)
    return "%.1f giorni" % (sec / 86400.0)


def sezione_a(w, d):
    w.p("=" * 78)
    w.p("A) TRAFFICO REPO (6 progetti)")
    w.p("=" * 78)
    for repo in d.repos:
        w.p("")
        w.p("-- " + repo.nome + " --")
        ana = repo.anagrafica
        if not ana.esito.ok:
            w.p("   ERRORE: repo non leggibile (HTTP %s)%s" % (
                ana.esito.status, ana.esito.messaggio))
            continue
        w.p("   Stelle: %s | Fork: %s | Watchers: %s" % (
            ana.stelle, ana.fork, ana.watchers))
        w.p("   Ultimo push: %s | Creato: %s | Visibilita: %s | Archiviato: %s" % (
            fmt_date(ana.push), data_solo(ana.creato), ana.visibilita,
            "si" if ana.archiviato else "no"))
        iss = repo.issue
        if iss.esito.ok and isinstance(iss.esito.data, list):
            parz = " (parziale, oltre 100)" if iss.troncato else ""
            w.p("   Issue aperte: %d | PR aperte: %d%s" % (iss.n_issue, iss.n_pr, parz))
        else:
            w.p("   Issue/PR: non leggibili (HTTP %s)%s" % (
                iss.esito.status, iss.esito.messaggio))
        rel = repo.release
        if rel.esito.ok and isinstance(rel.esito.data, list):
            if not rel.voci:
                w.p("   Release: nessuna")
            else:
                w.p("   Release: %d" % len(rel.voci))
                for tag, pubblicata, n_asset, scaricati in rel.voci:
                    w.p("      - tag %s (%s): %d asset, %d download" % (
                        tag, data_solo(pubblicata), n_asset, scaricati))
                w.p("   Download totali release: %d" % rel.download_totali)
        else:
            w.p("   Release: non leggibili (HTTP %s)%s" % (
                rel.esito.status, rel.esito.messaggio))
        vis = repo.views
        if vis.esito.ok and isinstance(vis.esito.data, dict):
            w.p("   Views 14gg: %s totali / %s unici" % (vis.totali, vis.unici))
        else:
            w.p("   Views 14gg: non accessibili (HTTP %s)%s" % (
                vis.esito.status, vis.esito.messaggio))
        clo = repo.clones
        if clo.esito.ok and isinstance(clo.esito.data, dict):
            w.p("   Clones 14gg: %s totali / %s unici" % (clo.totali, clo.unici))
        else:
            w.p("   Clones 14gg: non accessibili (HTTP %s)%s" % (
                clo.esito.status, clo.esito.messaggio))
        com = repo.commit
        if com.esito.ok and isinstance(com.esito.data, list) and com.esito.data:
            w.p("   Ultimo commit: %s | %s" % (
                fmt_date(com.data), (com.messaggio or "")[:70]))
        else:
            w.p("   Ultimo commit: non leggibile (HTTP %s)" % com.esito.status)


def sezione_b(w, d):
    w.p("")
    w.p("=" * 78)
    w.p("B) SOTTOMISSIONI (JOSS, pyOpenSci)")
    w.p("=" * 78)
    for caso in d.sottomissioni:
        w.p("")
        w.p("-- %s: %s/%s#%d (commenti nuovi dopo il %s) --" % (
            caso.nome, caso.org, caso.repo, caso.num, caso.soglia))
        vista = caso.vista
        if not vista.esito.ok:
            w.p("   ERRORE: issue non leggibile (HTTP %s)%s" % (
                vista.esito.status, vista.esito.messaggio))
            continue
        label = ", ".join(vista.label) or "nessuna"
        w.p("   Titolo: %s" % vista.titolo)
        w.p("   Stato: %s | Label: %s" % (vista.stato, label))
        w.p("   Creato: %s | Aggiornato: %s | Commenti totali: %s" % (
            fmt_date(vista.creato), fmt_date(vista.aggiornato), vista.commenti))
        ec = vista.esito_commenti
        if ec is not None and ec.ok and isinstance(ec.data, list):
            if vista.commenti_letti == 0:
                w.p("   Commenti: nessuno")
            else:
                w.p("   Ultimi 3 commenti (dal piu recente, su %d totali):" % (
                    vista.commenti_letti))
                for creata, login, tronco, nuovo in vista.ultimi:
                    w.p("      - %s | %s | %s%s" % (
                        fmt_date(creata), login, tronco, "  [NUOVO]" if nuovo else ""))
                primo = vista.ultimi[0]
                w.p("   Commento piu recente: %s il %s" % (
                    primo[1], fmt_date(primo[0])))
            w.p("   Commenti con data dal %s in poi (cioe' dopo il %s): %d" % (
                data_solo(vista.soglia_dt), caso.soglia, vista.nuovi))
        else:
            stato = ec.status if ec is not None else -1
            messaggio = ec.messaggio if ec is not None else ""
            w.p("   Commenti non leggibili (HTTP %s)%s" % (stato, messaggio))


def sezione_c(w, d):
    w.p("")
    w.p("=" * 78)
    w.p("C) MENZIONI (search API; esclusi i repo di Strugiss)")
    w.p("=" * 78)
    for vista in d.menzioni:
        w.p("")
        w.p("-- Termine: %s --" % vista.termine)
        for suffisso, esito in vista.errori:
            w.p("   Ricerca '%s' non riuscita (HTTP %s)%s" % (
                suffisso, esito.status, esito.messaggio))
        if not vista.ok_ricerca:
            continue
        w.p("   Risultati totali (issue+PR): %d | esterni ai repo Strugiss: %d" % (
            vista.totale, vista.esterni_count))
        if not vista.esterni_count:
            w.p("   Nessun risultato esterno.")
        for fn, tipo, num, titolo, stato, aggiornata in vista.voci:
            w.p("      - [%s] %s #%s: %s | stato=%s | agg. %s" % (
                fn, tipo, num, titolo, stato, data_solo(aggiornata)))
        if vista.altri:
            w.p("      ... e altri %d risultati esterni" % vista.altri)


def sezione_d(w, d):
    """D) CI / ACTIONS: testi 1:1 dal monolite; zero rete, input d.ci gia' raccolto.

    Contratto d.ci: lista di repo CI (o None), ciascuno con attributi:
      nome       nome del repo senza owner
      workflows  lista di workflow CI; se la chiamata della lista e' fallita
                 contiene un segnaposto (vista a nome None con esito non ok)
    Ogni workflow CI ha:
      vista      WorkflowVista (nome, path, stato)
      runs       lista di run CI; se la chiamata e' fallita contiene un
                 segnaposto (vista con esito non ok); vuota = nessun run
    Ogni run CI ha:
      vista      RunVista (numero, nome, branch, conclusione, creato)
      jobs       lista di job CI; se la chiamata e' fallita contiene un
                 segnaposto (JobFallitoVista a nome None con esito non ok);
                 vuota = nessun job marcato failure
    Ogni job CI ha:
      vista      JobFallitoVista (nome, step)
      log        Esito del log (ok -> primo errore) oppure None se il limite
                 config.MAX_LOG e' stato raggiunto
    """
    from . import config
    from .github_api import primo_errore

    w.p("")
    w.p("=" * 78)
    w.p("D) CI / ACTIONS (ultimi 2 run per ogni workflow)")
    w.p("=" * 78)
    for rc in d.ci or []:
        w.p("")
        w.p("-- " + rc.nome + " --")
        flusso = list(rc.workflows or [])
        if not flusso:
            w.p("   Nessun workflow.")
            continue
        vista0 = flusso[0].vista
        if not vista0.esito.ok and vista0.nome is None:
            if vista0.esito.status == 404:
                w.p("   Nessuna Actions/workflow (HTTP 404 - forse repo senza Actions o senza accesso).")
            else:
                w.p("   Workflow non leggibili (HTTP %s)%s" % (
                    vista0.esito.status, vista0.esito.messaggio))
            continue
        for wc in flusso:
            wv = wc.vista
            stato = "" if wv.stato == "active" else " [stato: %s]" % wv.stato
            w.p("   Workflow: %s (%s)%s" % (wv.nome, wv.path, stato))
            runs = list(wc.runs or [])
            if not runs:
                w.p("      Nessun run.")
                continue
            if not runs[0].vista.esito.ok:
                w.p("      Run non leggibili (HTTP %s)%s" % (
                    runs[0].vista.esito.status, runs[0].vista.esito.messaggio))
                continue
            for runc in runs:
                rv = runc.vista
                conc = rv.conclusione
                w.p("      - run #%s | %s | branch %s | %s | %s" % (
                    rv.numero, rv.nome, rv.branch, conc, fmt_date(rv.creato)))
                if rv.conclusione != "failure":
                    continue
                jobs = list(runc.jobs or [])
                if not jobs:
                    w.p("        nessun job marcato failure nei dettagli")
                    continue
                if not jobs[0].vista.esito.ok:
                    w.p("        jobs non leggibili (HTTP %s)%s" % (
                        jobs[0].vista.esito.status, jobs[0].vista.esito.messaggio))
                    continue
                for jc in jobs[:2]:
                    jv = jc.vista
                    w.p("        job fallito: %s | step: %s" % (jv.nome, jv.step))
                    if jc.log is None:
                        w.p("        log non scaricato (limite %d raggiunto)" % config.MAX_LOG)
                        continue
                    if jc.log.ok:
                        w.p("        primo errore: %s" % primo_errore(jc.log.data))
                    else:
                        w.p("        log non disponibile (HTTP %s)%s" % (
                            jc.log.status, jc.log.messaggio))


def sezione_e(w, d):
    """E) NOTIFICHE: testi 1:1 dal monolite; usa d.notifiche e d.esito_notifiche.

    d.esito_notifiche = valore gia' calcolato in raccolta: "assente", "OK",
    "HTTP <stato>" o "risposta inattesa" (fallback: d.notifiche.esito_accesso).
    """
    w.p("")
    w.p("=" * 78)
    w.p("E) NOTIFICHE (token GH_NOTIF_TOKEN)")
    w.p("=" * 78)
    v = d.notifiche
    esito = d.esito_notifiche
    if esito is None and v is not None:
        esito = v.esito_accesso
    if esito == "assente":
        w.p("   GH_NOTIF_TOKEN ASSENTE nel file .env -> sezione non eseguibile.")
        return
    if v is None:
        return
    if esito == "risposta inattesa":
        w.p("   NOTIFICHE: risposta inattesa dal server.")
        return
    if esito != "OK":
        st = v.esito.status if v.esito is not None else -1
        msg = v.esito.messaggio if v.esito is not None else ""
        if st in (401, 403):
            w.p("   NOTIFICHE: non accessibile (HTTP %d)%s" % (st, msg))
            w.p("   Il token esiste ma non ha permesso 'Notifications' (o e' scaduto).")
        else:
            w.p("   NOTIFICHE: errore (HTTP %s)%s" % (st, msg))
        return
    w.p("   Accesso OK (HTTP 200). Notifiche restituite: %d" % v.totale)
    if not v.totale:
        return
    for stato, tipo, titolo, repo, aggiornata in v.voci:
        w.p("   - [%s] %s | %s | %s | %s" % (
            stato, tipo, titolo, repo, fmt_date(aggiornata)))
    w.p("   Non lette: %d / %d" % (v.non_lette, v.totale))


def sezione_g(w, d):
    """G) ZENODO: testi 1:1 dal monolite; usa d.zenodo (ZenodoReportVista).

    Le etichette dei record (nome) arrivano da config.ZENODO_RECORDS, nello stesso
    ordine delle viste raccolte; d.zenodo None = raccolta non eseguita.
    """
    from . import config

    w.p("")
    w.p("=" * 78)
    w.p("G) ZENODO (record pubblici, senza token)")
    w.p("=" * 78)
    zen = d.zenodo
    if zen is None:
        w.p("   Dati non raccolti (raccolta non eseguita).")
        return
    for vista, (rid, nome) in zip(zen.viste or [], config.ZENODO_RECORDS):
        w.p("")
        w.p("-- %s (zenodo.%s) --" % (nome, rid))
        if not (vista.esito.ok and isinstance(vista.esito.data, dict)):
            w.p("   ERRORE (HTTP %s)%s" % (
                vista.esito.status, vista.esito.messaggio))
            continue
        titolo = vista.titolo or ""
        w.p("   Titolo: %s" % (titolo[:110] if titolo else "-"))
        w.p("   Pubblicato: %s | Versione: %s | DOI: 10.5281/zenodo.%s" % (
            vista.pubblicazione or "-", vista.versione or "-", rid))
        w.p("   Views: %s (%s uniche) | Download: %s (%s unici)" % (
            vista.views, vista.uniche, vista.download, vista.unici))
    w.p("")
    w.p("   TOTALE Zenodo (7 record): %d download complessivi | %d views (%d uniche)" % (
        zen.tot_download, zen.tot_views, zen.tot_uniche))


def sezione_h(w, d):
    """H) PYPI: testi 1:1 dal monolite; usa d.pypi_recenti/complessivo/meta.

    Il monolite annunciava il retry ("1 retry dopo 10 secondi...") prima di
    dormire, con lo status del primo tentativo (non conservato nelle viste):
    qui la riga compare solo se il retry e' avvenuto e il secondo tentativo e'
    ancora non disponibile, con lo status finale. Vista None = non raccolta.
    """
    from . import config

    w.p("")
    w.p("=" * 78)
    w.p("H) PYPI (pacchetto %s)" % config.PYPI_PACKAGE)
    w.p("=" * 78)
    rec = d.pypi_recenti
    if rec is None:
        w.p("   Download recenti: non raccolti (raccolta non eseguita).")
    else:
        if rec.retry_avvenuto and not (rec.esito.ok and isinstance(rec.esito.data, dict)):
            w.p("   %s non disponibile (HTTP %s): 1 retry dopo %d secondi..." % (
                "Statistiche 'recent'", rec.esito.status, config.RETRY_PYPI_SEC))
        if rec.esito.ok and isinstance(rec.esito.data, dict):
            w.p("   Download recenti: ultimo giorno %s | ultima settimana %s | ultimo mese %s" % (
                rec.last_day, rec.last_week, rec.last_month))
        else:
            w.p("   Download recenti: rate-limited, riprovare dopo (HTTP %s)" % (
                rec.esito.status))
    compl = d.pypi_complessivo
    if compl is None:
        w.p("   Totale complessivo: non raccolto (raccolta non eseguita).")
    else:
        if compl.retry_avvenuto and not (compl.esito.ok and isinstance(compl.esito.data, dict)):
            w.p("   %s non disponibile (HTTP %s): 1 retry dopo %d secondi..." % (
                "Totale complessivo", compl.esito.status, config.RETRY_PYPI_SEC))
        if compl.esito.ok and isinstance(compl.esito.data, dict):
            if compl.date_min and compl.date_max:
                intervallo = "dal %s al %s" % (compl.date_min, compl.date_max)
            else:
                intervallo = "intervallo ignoto"
            w.p("   Totale complessivo (senza mirror): %d download (%s)" % (
                compl.totale, intervallo))
        else:
            w.p("   Totale complessivo: rate-limited, riprovare dopo (HTTP %s)" % (
                compl.esito.status))
    meta = d.pypi_meta
    if meta is None:
        w.p("   Versione attuale: non raccolta (raccolta non eseguita).")
    elif meta.esito.ok and isinstance(meta.esito.data, dict):
        w.p("   Versione attuale: %s | requires_python: %s | upload: %s" % (
            meta.versione or "-", meta.requires_python or "-", data_solo(meta.upload)))
    else:
        w.p("   Versione attuale: non leggibile (HTTP %s)%s" % (
            meta.esito.status, meta.esito.messaggio))


def sezione_i(w, d):
    """I) CITAZIONI (OpenAlex): testi 1:1 dal monolite; usa d.openalex.

    voci = (doi, nome, LavoroVista | None), con None = DOI non ancora indicizzato;
    d.openalex None = raccolta non eseguita; autore None = vista assente.
    """
    from . import config

    w.p("")
    w.p("=" * 78)
    w.p("I) CITAZIONI (OpenAlex)")
    w.p("=" * 78)
    oa = d.openalex
    if oa is None:
        w.p("   Dati non raccolti (raccolta non eseguita).")
        return
    az = oa.autore
    if az is None:
        w.p("   Autore: non disponibile (raccolta non eseguita).")
    elif az.esito.ok and isinstance(az.esito.data, dict):
        if az.trovato:
            w.p("   Autore (ORCID %s): %s" % (config.ORCID, az.nome))
            w.p("   Lavori: %s | Citazioni totali: %s" % (az.lavori, az.citazioni))
        else:
            w.p("   Autore ORCID %s: nessun profilo OpenAlex trovato" % config.ORCID)
    else:
        w.p("   Autore: non disponibile (HTTP %s)%s" % (
            az.esito.status, az.esito.messaggio))
    w.p("")
    w.p("   DOI dei record Zenodo su OpenAlex (solo quelli trovati):")
    for doi, nome, lav in oa.voci or []:
        if lav is None:
            w.p("      - %s (%s): non ancora indicizzato" % (doi, nome))
            continue
        if not lav.trovato:
            w.p("      - %s (%s): errore (HTTP %s)%s" % (
                doi, nome, lav.esito.status, lav.esito.messaggio))
            continue
        w.p("      - %s (%s): %s | anno %s | citazioni %s" % (
            doi, nome, (lav.titolo or "")[:90], lav.anno, lav.citazioni))
    w.p("   Record indicizzati: %d su %d | citazioni complessive: %d" % (
        oa.trovati, len(config.ZENODO_RECORDS), oa.citazioni_totali))


def sezione_j(w, d):
    """J) CHAOSS-LITE: testi 1:1 dal monolite; usa d.chaoss.

    d.chaoss: lista di tuple (nome, ChaossVista) nello stesso ordine di
    config.REPOS (None = raccolta non eseguita), con bus factor, frequenza
    release, closure ratio e tempi gia' calcolati da github_api.chaoss.
    Nota di parita': il monolite etichettava il tempo mediano con il numero di
    issue del campione che avevano una prima risposta calcolata; la vista
    espone solo il campione completo (`campione`), qui usato al suo posto.
    """
    w.p("")
    w.p("=" * 78)
    w.p("J) CHAOSS-LITE (bus factor, frequenza release, tempi issue)")
    w.p("=" * 78)
    if d.chaoss is None:
        w.p("   Dati non raccolti (raccolta non eseguita).")
        return
    for nome, vista in d.chaoss:
        w.p("")
        w.p("-- " + nome + " --")
        esito = vista.esito
        bf = vista.bus_factor
        if esito is not None and not esito.ok:
            w.p("   Bus factor: non leggibile (HTTP %s)%s" % (
                esito.status, esito.messaggio))
        elif bf.n:
            parz_c = " (parziale, oltre 100)" if bf.parziale else ""
            w.p("   Bus factor grezzo: %d contributor%s | top: %s (%d commit, %.1f%% del totale)" % (
                bf.n, parz_c, bf.top_login, bf.top_commit, bf.top_quota))
        else:
            w.p("   Bus factor: n/d (nessun contributor)")
        fq = vista.frequenza
        if fq.n >= 2:
            w.p("   Frequenza release: %d release | intervallo medio %.1f giorni (min %.1f, max %.1f)" % (
                fq.n, fq.media_sec / 86400.0, fq.min_sec / 86400.0, fq.max_sec / 86400.0))
        else:
            w.p("   Frequenza release: n/d (%d release)" % fq.n)
        ei = vista.esito_issue
        if ei is None or not (ei.ok and isinstance(ei.data, list)):
            stato = ei.status if ei is not None else -1
            messaggio = ei.messaggio if ei is not None else ""
            w.p("   Issue: non leggibili (HTTP %s)%s" % (stato, messaggio))
            continue
        if not vista.totali:
            w.p("   Issue: n/d (nessuna issue)")
            continue
        parz = " (parziale, oltre 100)" if vista.parziale else ""
        w.p("   Issue: %d totali (%d chiuse, closure ratio %.0f%%)%s" % (
            vista.totali, vista.chiuse, vista.closure_ratio, parz))
        if vista.tempo_mediano_sec is not None:
            w.p("   Tempo mediano prima risposta (campione %d issue): %s" % (
                vista.campione, fmt_durata(vista.tempo_mediano_sec)))
        else:
            w.p("   Tempo mediano prima risposta: n/d (nessun commento di altri utenti nel campione)")
        w.p("   Issue senza risposta nel campione: %d su %d" % (
            vista.senza_risposta, vista.campione))
        if vista.prima_tempo_sec is not None:
            w.p("   Prima issue (piu vecchia): #%s del %s '%s' -> prima risposta in %s" % (
                vista.prima_num, data_solo(vista.prima_data), vista.prima_titolo,
                fmt_durata(vista.prima_tempo_sec)))
        else:
            w.p("   Prima issue (piu vecchia): #%s del %s '%s' -> prima risposta n/d" % (
                vista.prima_num, data_solo(vista.prima_data), vista.prima_titolo))


def sezione_k(w, d):
    """K) MENZIONI ESTERNE: Hacker News, Ecosyste.ms, Internet Archive (F3).

    Sola formattazione: le tre viste (d.hn, d.ecosystems, d.archive) arrivano
    gia' normalizzate dai moduli di raccolta hn_api/ecosystems_api/archive_api;
    None = raccolta non eseguita, valori mancanti = "n/d", esito non ok = riga
    con HTTP. Nessuna eccezione, nessun accesso di rete.
    """
    from . import config

    w.p("")
    w.p("=" * 78)
    w.p("K) MENZIONI ESTERNE (Hacker News, Ecosyste.ms, Internet Archive)")
    w.p("=" * 78)

    w.p("")
    w.p("-- Hacker News (hn.algolia.com) --")
    hn = d.hn
    if hn is None:
        w.p("   Non raccolto (raccolta non eseguita).")
    else:
        viste = list(hn.viste or [])
        url_vista = hn.url_vista
        n_ricerche = len(viste) + (1 if url_vista is not None else 0)
        w.p("   Ricerche: %d (%d termini + link ai repo) | hit rilevanti (dedup): %d" % (
            n_ricerche, len(viste), hn.dedup_totali))
        for vista in viste:
            if not vista.esito.ok:
                w.p('   Ricerca "%s" non riuscita (HTTP %s)%s' % (
                    vista.etichetta, vista.esito.status, vista.esito.messaggio))
                continue
            if vista.nb_hits is None:
                w.p('   Ricerca "%s": risposta inattesa' % vista.etichetta)
                continue
            voci = list(vista.voci or [])
            if not voci:
                w.p('   - "%s": %d hit' % (vista.etichetta, vista.rilevanti))
                continue
            prima = voci[0]
            w.p('   - "%s": %d hit | top: "%s" (%s, %s punti, %s commenti)' % (
                vista.etichetta, vista.rilevanti, prima.titolo or "n/d",
                data_solo(prima.created_at),
                "n/d" if prima.punti is None else prima.punti,
                "n/d" if prima.commenti is None else prima.commenti))
            for voce in voci[1:]:
                w.p('      top: "%s" (%s, %s punti, %s commenti)' % (
                    voce.titolo or "n/d", data_solo(voce.created_at),
                    "n/d" if voce.punti is None else voce.punti,
                    "n/d" if voce.commenti is None else voce.commenti))
        if url_vista is not None:
            if not url_vista.esito.ok:
                w.p("   Ricerca link ai repo (github.com/%s) non riuscita (HTTP %s)%s" % (
                    config.OWNER, url_vista.esito.status, url_vista.esito.messaggio))
            elif url_vista.nb_hits is None:
                w.p("   Ricerca link ai repo (github.com/%s): risposta inattesa" % config.OWNER)
            else:
                w.p("   Link ai repo (github.com/%s): %d hit" % (
                    config.OWNER, url_vista.rilevanti))

    w.p("")
    w.p("-- Ecosyste.ms (repos.ecosyste.ms, packages.ecosyste.ms) --")
    eco = d.ecosystems
    if eco is None:
        w.p("   Non raccolto (raccolta non eseguita).")
    else:
        for nome, vista in eco.repos or []:
            if vista is None or not vista.esito.ok:
                stato = -1 if vista is None else vista.esito.status
                if stato == 404:
                    w.p("   %s: non indicizzato (HTTP 404)" % nome)
                else:
                    w.p("   %s: errore HTTP %s%s" % (
                        nome, stato, "" if vista is None else vista.esito.messaggio))
                continue
            w.p("   %s: %s stelle | %s fork | %s issue | licenza %s | sinc. %s" % (
                nome,
                "n/d" if vista.stelle is None else vista.stelle,
                "n/d" if vista.fork is None else vista.fork,
                "n/d" if vista.issue_aperte is None else vista.issue_aperte,
                vista.licenza or "n/d",
                data_solo(vista.sincronizzato)))
        p = eco.pacchetto
        if p is None or not p.esito.ok:
            stato = -1 if p is None else p.esito.status
            nome_p = p.nome if p is not None and p.nome else config.PYPI_PACKAGE
            if stato == 404:
                w.p("   Pacchetto %s (%s): non indicizzato (HTTP 404)" % (
                    nome_p, config.ECOSYSTEMS_REGISTRY))
            else:
                w.p("   Pacchetto %s (%s): errore HTTP %s%s" % (
                    nome_p, config.ECOSYSTEMS_REGISTRY, stato,
                    "" if p is None else p.esito.messaggio))
        else:
            versione = ("v" + p.ultima_versione) if p.ultima_versione else "n/d"
            w.p("   Pacchetto %s (%s): %s del %s | %s versioni | dipendenti: %s pacchetti / %s repo" % (
                p.nome or config.PYPI_PACKAGE, config.ECOSYSTEMS_REGISTRY,
                versione, data_solo(p.ultima_data),
                "n/d" if p.versioni is None else p.versioni,
                "n/d" if p.dipendenti_pacchetti is None else p.dipendenti_pacchetti,
                "n/d" if p.dipendenti_repo is None else p.dipendenti_repo))

    w.p("")
    w.p("-- Internet Archive (archive.org) --")
    arch = d.archive
    if arch is None:
        w.p("   Non raccolto (raccolta non eseguita).")
    else:
        for vista in arch.viste or []:
            if not vista.esito.ok:
                w.p("   %s: ricerca non riuscita (HTTP %s)" % (
                    vista.etichetta, vista.esito.status))
                continue
            if vista.num_found is None:
                w.p("   %s: risposta inattesa (archivio non disponibile per la query)" % (
                    vista.etichetta))
                continue
            items = list(vista.items or [])
            if not items:
                w.p("   %s: %d item" % (vista.etichetta, vista.num_found))
                continue
            prima = items[0]
            w.p('   %s: %d item | top: "%s" (%s)' % (
                vista.etichetta, vista.num_found, prima.titolo or "n/d",
                data_solo(prima.data)))
            for item in items[1:]:
                w.p('      top: "%s" (%s)' % (item.titolo or "n/d", data_solo(item.data)))
        w.p("   Nota: i risultati Internet Archive sono match full-text (non esatto).")


def sezione_f(w, d):
    """F) SINTESI: testi 1:1 dal monolite; d.azioni e' gia' pronta e qui si stampa.

    Usa d.statistiche (le chiavi STATS del monolite: stelle, fork, download,
    issue_aperte, pr_aperte, notifiche_totali, notifiche_unread) e d.esito_notifiche
    (fallback: d.notifiche.esito_accesso); statistiche assenti = zeri.
    """
    st = d.statistiche or {}
    esito = d.esito_notifiche
    if esito is None and d.notifiche is not None:
        esito = d.notifiche.esito_accesso
    if esito is None:
        esito = "n/d"
    w.p("")
    w.p("=" * 78)
    w.p("F) SINTESI")
    w.p("=" * 78)
    w.p("   Stelle totali (6 repo): %d" % st.get("stelle", 0))
    w.p("   Fork totali: %d" % st.get("fork", 0))
    w.p("   Download totali release: %d" % st.get("download", 0))
    w.p("   Issue aperte: %d | PR aperte: %d" % (st.get("issue_aperte", 0), st.get("pr_aperte", 0)))
    w.p("   Notifiche: %d totali, %d non lette (accesso: %s)" % (
        st.get("notifiche_totali", 0), st.get("notifiche_unread", 0), esito))
    w.p("")
    w.p("   RICHIEDE AZIONE?")
    if d.azioni:
        for a in d.azioni:
            w.p("   - SI: %s" % a)
    else:
        w.p("   - NO: nessuna azione richiesta.")


def render(data, writer):
    """Report completo sul writer: intestazione, A-J, sintesi F, chiusura a 3 righe.

    Stesso ordine del piano F1; il writer resta aperto (lo chiude il chiamante).
    """
    from . import config

    w = writer
    avvio = data.avvio if data.avvio is not None else datetime.datetime.now()
    cont = data.contatori if data.contatori is not None else Contatori()
    client = data.client_usato if data.client_usato is not None else "n/d"
    notif = ("presente (%d caratteri)" % data.notif_token_caratteri) if data.notif_token_caratteri else "ASSENTE"
    w.p("CHECK GITHUB — report di sola lettura (N47Lens)")
    w.p("Data esecuzione: %s (locale)" % avvio.strftime("%Y-%m-%d %H:%M"))
    w.p("Client HTTP: %s | Pausa tra chiamate: %.1fs | Timeout: %ds | Retry: singolo su 429/5xx" % (
        client, config.SLEEP, config.TIMEOUT_SEC))
    w.p("Token: GITHUB_TOKEN presente (%d caratteri), GH_NOTIF_TOKEN %s. (valori mai stampati)" % (
        data.token_caratteri or 0, notif))
    sezione_a(w, data)
    sezione_b(w, data)
    sezione_c(w, data)
    sezione_d(w, data)
    sezione_e(w, data)
    sezione_f(w, data)
    sezione_g(w, data)
    sezione_h(w, data)
    sezione_i(w, data)
    sezione_j(w, data)
    sezione_k(w, data)
    w.p("")
    w.p("Rate limit GitHub (ultima chiamata): %s residui su %s" % (
        cont.rate_remaining, cont.rate_limit))
    w.p("Chiamate HTTP totali: %d (incluse le ripetizioni da retry)" % cont.chiamate)
    w.p("Copia del report salvata in: %s" % writer.path)
