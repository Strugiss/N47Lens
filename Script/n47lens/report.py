# -*- coding: utf-8 -*-
"""Rendering del report PublishMonitor: Writer, ReportData, sezioni A-K.

Zero chiamate HTTP: il modulo importa solo dataclass delle viste, core.Contatori
e stdlib; produce testo con il doppio output video+file del monolite. I testi
utente vivono nei cataloghi `n47lens.i18n` (italiano e inglese) e vengono
selezionati con `render(data, writer, lingua=...)`; i valori dinamici restano
dati. `lingua=None` usa `config.REPORT_LANGUAGE` (default `en` da F3).
`fmt_durata` accetta la lingua; il suo default di firma resta italiano per
retrocompatibilita', mentre i renderer passano sempre la lingua effettiva.
`MemoryWriter` offre la stessa interfaccia `p()` di `Writer` per la GUI e i test.

Nessun side effect all'import: la riconfigurazione utf-8 di `sys.stdout` vive
in `cli.main`, dove serve davvero (console Windows cp1252).
"""

import datetime
from dataclasses import dataclass, field

from .archive_api import ArchiveReportVista
from .core import Contatori
from .ecosystems_api import EcosystemsReportVista
from .github_api import (CommitVista, IssueAperteVista, MenzioniVista,
                         NotificheVista, ReleaseVista, RepoVista,
                         SottomissioneVista, TrafficoVista)
from .hn_api import HnReportVista
from .i18n import lingua_valida, t
from .openalex_api import OpenAlexVista
from .pypi_api import PypiMetaVista, PypiOverallVista, PypiRecentVista
from .zenodo_api import ZenodoReportVista


class MemoryWriter:
    """Writer in memoria con lo stesso contratto `p()`/`path` di `Writer`."""

    def __init__(self, path: str = "") -> None:
        self.path = path
        self.righe: list[str] = []

    def p(self, s=""):
        self.righe.append(str(s))

    def close(self):
        pass

    def testo(self) -> str:
        """Testo completo accumulato, con newline finale per riga."""
        return "".join(riga + "\n" for riga in self.righe)


class Azione(str):
    """Azione strutturata per "RICHIEDE AZIONE?" (D-4: codice + parametri).

    E' una sottoclasse di `str` per restare compatibile con i consumatori che
    trattano `ReportData.azioni` come stringhe (report HTML e test esistenti):
    il valore stringa e' il testo italiano, mentre `report.sezione_f` usa
    `codice`/`parametri` per tradurre nella lingua scelta. Le stringhe semplici
    restano accettate e vengono stampate cosi' come sono (fallback legacy).
    """

    codice: str
    parametri: dict

    def __new__(cls, codice: str, parametri: dict | None = None) -> "Azione":
        parametri_dict = dict(parametri or {})
        testo = t("it", "azione." + codice, **parametri_dict)
        obj = super().__new__(cls, testo)
        obj.codice = codice
        obj.parametri = parametri_dict
        return obj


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
    owner: str | None = None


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
class PypiBlocco:
    """Un pacchetto PyPI con le tre viste della sezione H."""

    pacchetto: str
    recenti: PypiRecentVista | None
    complessivo: PypiOverallVista | None
    meta: PypiMetaVista | None


@dataclass
class ReportData:
    """Contratto d'ingresso del rendering: viste A-J, azioni, contatori e meta.

    Sezioni A-C (prima parte): repos, sottomissioni, menzioni.
    Sezioni D-J (seconda parte): campi con default None.
    `azioni` accetta `Azione` (tradotta) oppure stringhe (fallback).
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
    pypi: list[PypiBlocco] | None = None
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


def _lingua(lingua):
    """Lingua effettiva: quella richiesta o `config.REPORT_LANGUAGE` (default en)."""
    from . import config

    return lingua_valida(config.REPORT_LANGUAGE if lingua is None else lingua)


def _esito_testo(esito, lingua):
    """Traduce i valori noti di `esito_notifiche`; HTTP/OK restano dati."""
    chiavi = {
        "assente": "esito.assente",
        "risposta inattesa": "esito.risposta_inattesa",
        "n/d": "esito.nd",
    }
    if esito in chiavi:
        return t(lingua, chiavi[esito])
    return str(esito)


def _testo_azione(azione, lingua):
    """Testo di un'azione: `Azione` tradotta, stringa semplice invariata."""
    if isinstance(azione, Azione):
        return t(lingua, "azione." + azione.codice, **azione.parametri)
    return str(azione)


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


def fmt_durata(sec, lingua="it"):
    """Durata leggibile; il default di firma resta italiano per compatibilita'."""
    codice = lingua_valida(lingua)
    if sec is None:
        return t(codice, "comune.nd")
    if sec < 90 * 60:
        return "%.0f min" % (sec / 60.0)
    if sec < 48 * 3600:
        return "%.1f h" % (sec / 3600.0)
    return t(codice, "durata.giorni", n=sec / 86400.0)


def sezione_a(w, d, lingua=None):
    lingua = _lingua(lingua)
    w.p("=" * 78)
    w.p(t(lingua, "a.titolo", n=len(d.repos)))
    w.p("=" * 78)
    multi = len({r.owner for r in d.repos if r.owner}) > 1
    owner_corrente = None
    for repo in d.repos:
        if multi and repo.owner and repo.owner != owner_corrente:
            owner_corrente = repo.owner
            w.p("")
            w.p("## " + repo.owner + " ##")
        w.p("")
        etichetta = (repo.owner + "/" + repo.nome) if multi and repo.owner else repo.nome
        w.p("-- " + etichetta + " --")
        ana = repo.anagrafica
        if not ana.esito.ok:
            w.p(t(lingua, "a.repo_errore", status=ana.esito.status,
                  msg=ana.esito.messaggio))
            continue
        w.p(t(lingua, "a.anagrafica", stelle=ana.stelle, fork=ana.fork,
              watchers=ana.watchers))
        w.p(t(lingua, "a.push", push=fmt_date(ana.push), creato=data_solo(ana.creato),
              visibilita=ana.visibilita,
              archiviato=t(lingua, "comune.si" if ana.archiviato else "comune.no")))
        iss = repo.issue
        if iss.esito.ok and isinstance(iss.esito.data, list):
            parz = t(lingua, "comune.parziale") if iss.troncato else ""
            w.p(t(lingua, "a.issue", issue=iss.n_issue, pr=iss.n_pr, parziale=parz))
        else:
            w.p(t(lingua, "a.issue_errore", status=iss.esito.status,
                  msg=iss.esito.messaggio))
        rel = repo.release
        if rel.esito.ok and isinstance(rel.esito.data, list):
            if not rel.voci:
                w.p(t(lingua, "a.release_nessuna"))
            else:
                w.p(t(lingua, "a.release_n", n=len(rel.voci)))
                for tag, pubblicata, n_asset, scaricati in rel.voci:
                    w.p(t(lingua, "a.release_voce", tag=tag,
                          data=data_solo(pubblicata), asset=n_asset,
                          download=scaricati))
                w.p(t(lingua, "a.release_download", n=rel.download_totali))
        else:
            w.p(t(lingua, "a.release_errore", status=rel.esito.status,
                  msg=rel.esito.messaggio))
        vis = repo.views
        if vis.esito.ok and isinstance(vis.esito.data, dict):
            w.p(t(lingua, "a.views", totali=vis.totali, unici=vis.unici))
        else:
            w.p(t(lingua, "a.views_errore", status=vis.esito.status,
                  msg=vis.esito.messaggio))
        clo = repo.clones
        if clo.esito.ok and isinstance(clo.esito.data, dict):
            w.p(t(lingua, "a.clones", totali=clo.totali, unici=clo.unici))
        else:
            w.p(t(lingua, "a.clones_errore", status=clo.esito.status,
                  msg=clo.esito.messaggio))
        com = repo.commit
        if com.esito.ok and isinstance(com.esito.data, list) and com.esito.data:
            w.p(t(lingua, "a.commit", data=fmt_date(com.data),
                  messaggio=(com.messaggio or "")[:70]))
        else:
            w.p(t(lingua, "a.commit_errore", status=com.esito.status))


def sezione_b(w, d, lingua=None):
    lingua = _lingua(lingua)
    w.p("")
    w.p("=" * 78)
    w.p(t(lingua, "b.titolo"))
    w.p("=" * 78)
    for caso in d.sottomissioni:
        w.p("")
        w.p(t(lingua, "b.caso", nome=caso.nome, org=caso.org, repo=caso.repo,
              num=caso.num, soglia=caso.soglia))
        vista = caso.vista
        if not vista.esito.ok:
            w.p(t(lingua, "b.errore", status=vista.esito.status,
                  msg=vista.esito.messaggio))
            continue
        label = ", ".join(vista.label) or t(lingua, "b.label_nessuna")
        w.p(t(lingua, "b.titolo_issue", titolo=vista.titolo))
        w.p(t(lingua, "b.stato_label", stato=vista.stato, label=label))
        w.p(t(lingua, "b.tempi", creato=fmt_date(vista.creato),
              aggiornato=fmt_date(vista.aggiornato), commenti=vista.commenti))
        ec = vista.esito_commenti
        if ec is not None and ec.ok and isinstance(ec.data, list):
            if vista.commenti_letti == 0:
                w.p(t(lingua, "b.commenti_nessuno"))
            else:
                w.p(t(lingua, "b.commenti_ultimi", n=vista.commenti_letti))
                for creata, login, tronco, nuovo in vista.ultimi:
                    w.p(t(lingua, "b.commento_voce", data=fmt_date(creata),
                          login=login, tronco=tronco,
                          nuovo=t(lingua, "b.nuovo") if nuovo else ""))
                primo = vista.ultimi[0]
                w.p(t(lingua, "b.commento_recente", login=primo[1],
                      data=fmt_date(primo[0])))
            w.p(t(lingua, "b.commenti_nuovi", dal=data_solo(vista.soglia_dt),
                  soglia=caso.soglia, n=vista.nuovi))
        else:
            stato = ec.status if ec is not None else -1
            messaggio = ec.messaggio if ec is not None else ""
            w.p(t(lingua, "b.commenti_errore", status=stato, msg=messaggio))


def sezione_c(w, d, lingua=None):
    lingua = _lingua(lingua)
    w.p("")
    w.p("=" * 78)
    w.p(t(lingua, "c.titolo"))
    w.p("=" * 78)
    for vista in d.menzioni:
        w.p("")
        w.p(t(lingua, "c.termine", termine=vista.termine))
        for suffisso, esito in vista.errori:
            w.p(t(lingua, "c.errore", suffisso=suffisso, status=esito.status,
                  msg=esito.messaggio))
        if not vista.ok_ricerca:
            continue
        w.p(t(lingua, "c.risultati", totale=vista.totale,
              esterni=vista.esterni_count))
        if not vista.esterni_count:
            w.p(t(lingua, "c.nessun_esterno"))
        for fn, tipo, num, titolo, stato, aggiornata in vista.voci:
            w.p(t(lingua, "c.voce", fn=fn, tipo=tipo, num=num, titolo=titolo,
                  stato=stato, data=data_solo(aggiornata)))
        if vista.altri:
            w.p(t(lingua, "c.altri", n=vista.altri))


def sezione_d(w, d, lingua=None):
    """D) CI / ACTIONS: testi dai cataloghi; zero rete, input d.ci gia' raccolto.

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

    lingua = _lingua(lingua)
    w.p("")
    w.p("=" * 78)
    w.p(t(lingua, "d.titolo"))
    w.p("=" * 78)
    for rc in d.ci or []:
        w.p("")
        w.p("-- " + rc.nome + " --")
        flusso = list(rc.workflows or [])
        if not flusso:
            w.p(t(lingua, "d.nessun_workflow"))
            continue
        vista0 = flusso[0].vista
        if not vista0.esito.ok and vista0.nome is None:
            if vista0.esito.status == 404:
                w.p(t(lingua, "d.actions_404"))
            else:
                w.p(t(lingua, "d.workflow_errore", status=vista0.esito.status,
                      msg=vista0.esito.messaggio))
            continue
        for wc in flusso:
            wv = wc.vista
            stato = "" if wv.stato == "active" else t(lingua, "d.workflow_stato",
                                                      stato=wv.stato)
            w.p(t(lingua, "d.workflow", nome=wv.nome, path=wv.path, stato=stato))
            runs = list(wc.runs or [])
            if not runs:
                w.p(t(lingua, "d.nessun_run"))
                continue
            if not runs[0].vista.esito.ok:
                w.p(t(lingua, "d.run_errore", status=runs[0].vista.esito.status,
                      msg=runs[0].vista.esito.messaggio))
                continue
            for runc in runs:
                rv = runc.vista
                conc = rv.conclusione
                w.p(t(lingua, "d.run", numero=rv.numero, nome=rv.nome,
                      branch=rv.branch, conclusione=conc,
                      data=fmt_date(rv.creato)))
                if rv.conclusione != "failure":
                    continue
                jobs = list(runc.jobs or [])
                if not jobs:
                    w.p(t(lingua, "d.nessun_job"))
                    continue
                if not jobs[0].vista.esito.ok:
                    w.p(t(lingua, "d.jobs_errore", status=jobs[0].vista.esito.status,
                          msg=jobs[0].vista.esito.messaggio))
                    continue
                for jc in jobs[:2]:
                    jv = jc.vista
                    w.p(t(lingua, "d.job", nome=jv.nome, step=jv.step))
                    if jc.log is None:
                        w.p(t(lingua, "d.log_limite", n=config.MAX_LOG))
                        continue
                    if jc.log.ok:
                        w.p(t(lingua, "d.primo_errore",
                              errore=primo_errore(jc.log.data)))
                    else:
                        w.p(t(lingua, "d.log_errore", status=jc.log.status,
                              msg=jc.log.messaggio))


def sezione_e(w, d, lingua=None):
    """E) NOTIFICHE: testi dai cataloghi; usa d.notifiche e d.esito_notifiche.

    d.esito_notifiche = valore gia' calcolato in raccolta: "assente", "OK",
    "HTTP <stato>" o "risposta inattesa" (fallback: d.notifiche.esito_accesso).
    """
    lingua = _lingua(lingua)
    w.p("")
    w.p("=" * 78)
    w.p(t(lingua, "e.titolo"))
    w.p("=" * 78)
    v = d.notifiche
    esito = d.esito_notifiche
    if esito is None and v is not None:
        esito = v.esito_accesso
    if esito == "assente":
        w.p(t(lingua, "e.token_assente"))
        return
    if v is None:
        return
    if esito == "risposta inattesa":
        w.p(t(lingua, "e.risposta_inattesa"))
        return
    if esito != "OK":
        st = v.esito.status if v.esito is not None else -1
        msg = v.esito.messaggio if v.esito is not None else ""
        if st in (401, 403):
            w.p(t(lingua, "e.non_accessibile", status=st, msg=msg))
            w.p(t(lingua, "e.permesso"))
        else:
            w.p(t(lingua, "e.errore", status=st, msg=msg))
        return
    w.p(t(lingua, "e.ok", n=v.totale))
    if not v.totale:
        return
    for stato, tipo, titolo, repo, aggiornata in v.voci:
        w.p(t(lingua, "e.voce", stato=stato, tipo=tipo, titolo=titolo,
              repo=repo, data=fmt_date(aggiornata)))
    w.p(t(lingua, "e.non_lette", n=v.non_lette, totale=v.totale))


def sezione_g(w, d, lingua=None):
    """G) ZENODO: testi dai cataloghi; usa d.zenodo (ZenodoReportVista).

    Le etichette dei record (nome) arrivano da config.ZENODO_RECORDS, nello stesso
    ordine delle viste raccolte; d.zenodo None = raccolta non eseguita. Il totale
    usa il conteggio reale dei record configurati (C3: 8, non 7).
    """
    from . import config

    lingua = _lingua(lingua)
    w.p("")
    w.p("=" * 78)
    w.p(t(lingua, "g.titolo"))
    w.p("=" * 78)
    zen = d.zenodo
    if zen is None:
        w.p(t(lingua, "comune.dati_non_raccolti"))
        return
    for vista, (rid, nome) in zip(zen.viste or [], config.ZENODO_RECORDS):
        w.p("")
        w.p(t(lingua, "g.record", nome=nome, rid=rid))
        if not (vista.esito.ok and isinstance(vista.esito.data, dict)):
            w.p(t(lingua, "g.errore", status=vista.esito.status,
                  msg=vista.esito.messaggio))
            continue
        titolo = vista.titolo or ""
        w.p(t(lingua, "g.titolo_record", titolo=titolo[:110] if titolo else "-"))
        w.p(t(lingua, "g.pubblicato", data=vista.pubblicazione or "-",
              versione=vista.versione or "-", rid=rid))
        w.p(t(lingua, "g.statistiche", views=vista.views, uniche=vista.uniche,
              download=vista.download, unici=vista.unici))
    w.p("")
    w.p(t(lingua, "g.totale", n=len(config.ZENODO_RECORDS),
          download=zen.tot_download, views=zen.tot_views,
          uniche=zen.tot_uniche))


def sezione_h(w, d, lingua=None):
    """H) PYPI: testi dai cataloghi; usa d.pypi_recenti/complessivo/meta.

    Il monolite annunciava il retry ("1 retry dopo 10 secondi...") prima di
    dormire, con lo status del primo tentativo (non conservato nelle viste):
    qui la riga compare solo se il retry e' avvenuto e il secondo tentativo e'
    ancora non disponibile, con lo status finale. Vista None = non raccolta.
    """
    from . import config

    lingua = _lingua(lingua)
    w.p("")
    w.p("=" * 78)
    blocchi = d.pypi
    if blocchi is None:
        blocchi = [PypiBlocco(config.PYPI_PACKAGE, d.pypi_recenti,
                              d.pypi_complessivo, d.pypi_meta)]
    if not blocchi:
        w.p(t(lingua, "h.titolo", pacchetto=t(lingua, "comune.nd")))
        w.p("=" * 78)
        w.p(t(lingua, "h.nessun_pacchetto"))
        return
    multi = len(blocchi) > 1
    if multi:
        w.p(t(lingua, "h.titolo_multi", n=len(blocchi)))
    else:
        pacchetto = blocchi[0].pacchetto if blocchi else config.PYPI_PACKAGE
        w.p(t(lingua, "h.titolo", pacchetto=pacchetto))
    w.p("=" * 78)
    for blocco in blocchi:
        if multi:
            w.p("")
            w.p("-- " + blocco.pacchetto + " --")
        _blocco_h(w, blocco, lingua)


def _blocco_h(w, blocco, lingua):
    from . import config

    rec = blocco.recenti
    if rec is None:
        w.p(t(lingua, "h.recenti_non_raccolti"))
    else:
        if rec.retry_avvenuto and not (rec.esito.ok and isinstance(rec.esito.data, dict)):
            w.p(t(lingua, "h.retry", nome=t(lingua, "h.nome_recenti"),
                  status=rec.esito.status, secondi=config.RETRY_PYPI_SEC))
        if rec.esito.ok and isinstance(rec.esito.data, dict):
            w.p(t(lingua, "h.recenti", giorno=rec.last_day,
                  settimana=rec.last_week, mese=rec.last_month))
        else:
            w.p(t(lingua, "h.recenti_rate", status=rec.esito.status))
    compl = blocco.complessivo
    if compl is None:
        w.p(t(lingua, "h.complessivo_non_raccolto"))
    else:
        if compl.retry_avvenuto and not (compl.esito.ok and isinstance(compl.esito.data, dict)):
            w.p(t(lingua, "h.retry", nome=t(lingua, "h.nome_complessivo"),
                  status=compl.esito.status, secondi=config.RETRY_PYPI_SEC))
        if compl.esito.ok and isinstance(compl.esito.data, dict):
            if compl.date_min and compl.date_max:
                intervallo = t(lingua, "h.intervallo", min=compl.date_min,
                               max=compl.date_max)
            else:
                intervallo = t(lingua, "h.intervallo_ignoto")
            w.p(t(lingua, "h.complessivo", n=compl.totale, intervallo=intervallo))
        else:
            w.p(t(lingua, "h.complessivo_rate", status=compl.esito.status))
    meta = blocco.meta
    if meta is None:
        w.p(t(lingua, "h.meta_non_raccolta"))
    elif meta.esito.ok and isinstance(meta.esito.data, dict):
        w.p(t(lingua, "h.meta", versione=meta.versione or "-",
              python=meta.requires_python or "-", upload=data_solo(meta.upload)))
    else:
        w.p(t(lingua, "h.meta_errore", status=meta.esito.status,
              msg=meta.esito.messaggio))


def sezione_i(w, d, lingua=None):
    """I) CITAZIONI (OpenAlex): testi dai cataloghi; usa d.openalex.

    voci = (doi, nome, LavoroVista | None), con None = DOI non ancora indicizzato;
    d.openalex None = raccolta non eseguita; autore None = vista assente.
    """
    from . import config

    lingua = _lingua(lingua)
    w.p("")
    w.p("=" * 78)
    w.p(t(lingua, "i.titolo"))
    w.p("=" * 78)
    oa = d.openalex
    if oa is None:
        w.p(t(lingua, "comune.dati_non_raccolti"))
        return
    az = oa.autore
    if az is None:
        w.p(t(lingua, "i.autore_non_raccolto"))
    elif az.esito.ok and isinstance(az.esito.data, dict):
        if az.trovato:
            w.p(t(lingua, "i.autore", orcid=config.ORCID, nome=az.nome))
            w.p(t(lingua, "i.lavori", lavori=az.lavori, citazioni=az.citazioni))
        else:
            w.p(t(lingua, "i.autore_assente", orcid=config.ORCID))
    else:
        w.p(t(lingua, "i.autore_errore", status=az.esito.status,
              msg=az.esito.messaggio))
    w.p("")
    w.p(t(lingua, "i.doi_titolo"))
    for doi, nome, lav in oa.voci or []:
        if lav is None:
            w.p(t(lingua, "i.doi_assente", doi=doi, nome=nome))
            continue
        if not lav.trovato:
            w.p(t(lingua, "i.doi_errore", doi=doi, nome=nome,
                  status=lav.esito.status, msg=lav.esito.messaggio))
            continue
        w.p(t(lingua, "i.doi", doi=doi, nome=nome,
              titolo=(lav.titolo or "")[:90], anno=lav.anno,
              citazioni=lav.citazioni))
    w.p(t(lingua, "i.record", trovati=oa.trovati,
          totali=len(config.ZENODO_RECORDS), citazioni=oa.citazioni_totali))


def sezione_j(w, d, lingua=None):
    """J) CHAOSS-LITE: testi dai cataloghi; usa d.chaoss.

    d.chaoss: lista di tuple (nome, ChaossVista) nello stesso ordine di
    config.REPOS (None = raccolta non eseguita), con bus factor, frequenza
    release, closure ratio e tempi gia' calcolati da github_api.chaoss.
    Nota di parita': il monolite etichettava il tempo mediano con il numero di
    issue del campione che avevano una prima risposta calcolata; la vista
    espone solo il campione completo (`campione`), qui usato al suo posto.
    """
    lingua = _lingua(lingua)
    w.p("")
    w.p("=" * 78)
    w.p(t(lingua, "j.titolo"))
    w.p("=" * 78)
    if d.chaoss is None:
        w.p(t(lingua, "comune.dati_non_raccolti"))
        return
    for nome, vista in d.chaoss:
        w.p("")
        w.p("-- " + nome + " --")
        esito = vista.esito
        bf = vista.bus_factor
        if esito is not None and not esito.ok:
            w.p(t(lingua, "j.bf_errore", status=esito.status,
                  msg=esito.messaggio))
        elif bf.n:
            parz_c = t(lingua, "comune.parziale") if bf.parziale else ""
            w.p(t(lingua, "j.bf", n=bf.n, parziale=parz_c,
                  login=bf.top_login, commit=bf.top_commit, quota=bf.top_quota))
        else:
            w.p(t(lingua, "j.bf_nd"))
        fq = vista.frequenza
        if fq.n >= 2:
            w.p(t(lingua, "j.frequenza", n=fq.n, media=fq.media_sec / 86400.0,
                  min=fq.min_sec / 86400.0, max=fq.max_sec / 86400.0))
        else:
            w.p(t(lingua, "j.frequenza_nd", n=fq.n))
        ei = vista.esito_issue
        if ei is None or not (ei.ok and isinstance(ei.data, list)):
            stato = ei.status if ei is not None else -1
            messaggio = ei.messaggio if ei is not None else ""
            w.p(t(lingua, "j.issue_errore", status=stato, msg=messaggio))
            continue
        if not vista.totali:
            w.p(t(lingua, "j.issue_nd"))
            continue
        parz = t(lingua, "comune.parziale") if vista.parziale else ""
        w.p(t(lingua, "j.issue", totali=vista.totali, chiuse=vista.chiuse,
              ratio=vista.closure_ratio, parziale=parz))
        if vista.tempo_mediano_sec is not None:
            w.p(t(lingua, "j.tempo", campione=vista.campione,
                  tempo=fmt_durata(vista.tempo_mediano_sec, lingua)))
        else:
            w.p(t(lingua, "j.tempo_nd"))
        w.p(t(lingua, "j.senza", senza=vista.senza_risposta,
              campione=vista.campione))
        if vista.prima_tempo_sec is not None:
            w.p(t(lingua, "j.prima", num=vista.prima_num,
                  data=data_solo(vista.prima_data), titolo=vista.prima_titolo,
                  tempo=fmt_durata(vista.prima_tempo_sec, lingua)))
        else:
            w.p(t(lingua, "j.prima_nd", num=vista.prima_num,
                  data=data_solo(vista.prima_data), titolo=vista.prima_titolo))


def sezione_k(w, d, lingua=None):
    """K) MENZIONI ESTERNE: Hacker News, Ecosyste.ms, Internet Archive.

    Sola formattazione: le tre viste (d.hn, d.ecosystems, d.archive) arrivano
    gia' normalizzate dai moduli di raccolta hn_api/ecosystems_api/archive_api;
    None = raccolta non eseguita, valori mancanti = "n/d", esito non ok = riga
    con HTTP. Nessuna eccezione, nessun accesso di rete.
    """
    from . import config

    lingua = _lingua(lingua)
    nd = t(lingua, "comune.nd")
    w.p("")
    w.p("=" * 78)
    w.p(t(lingua, "k.titolo"))
    w.p("=" * 78)

    w.p("")
    w.p(t(lingua, "k.hn"))
    hn = d.hn
    if hn is None:
        w.p(t(lingua, "comune.non_raccolto"))
    else:
        viste = list(hn.viste or [])
        url_vista = hn.url_vista
        n_ricerche = len(viste) + (1 if url_vista is not None else 0)
        w.p(t(lingua, "k.hn_ricerche", n=n_ricerche, termini=len(viste),
              rilevanti=hn.dedup_totali))
        for vista in viste:
            if not vista.esito.ok:
                w.p(t(lingua, "k.hn_errore", etichetta=vista.etichetta,
                      status=vista.esito.status, msg=vista.esito.messaggio))
                continue
            if vista.nb_hits is None:
                w.p(t(lingua, "k.hn_inattesa", etichetta=vista.etichetta))
                continue
            voci = list(vista.voci or [])
            if not voci:
                w.p(t(lingua, "k.hn_hit", etichetta=vista.etichetta,
                      n=vista.rilevanti))
                continue
            prima = voci[0]
            w.p(t(lingua, "k.hn_top", etichetta=vista.etichetta,
                  n=vista.rilevanti, titolo=prima.titolo or nd,
                  data=data_solo(prima.created_at),
                  punti=nd if prima.punti is None else prima.punti,
                  commenti=nd if prima.commenti is None else prima.commenti))
            for voce in voci[1:]:
                w.p(t(lingua, "k.hn_top_coda", titolo=voce.titolo or nd,
                      data=data_solo(voce.created_at),
                      punti=nd if voce.punti is None else voce.punti,
                      commenti=nd if voce.commenti is None else voce.commenti))
        if url_vista is not None:
            if not url_vista.esito.ok:
                w.p(t(lingua, "k.hn_link_errore", owner=", ".join(config.OWNERS),
                      status=url_vista.esito.status,
                      msg=url_vista.esito.messaggio))
            elif url_vista.nb_hits is None:
                w.p(t(lingua, "k.hn_link_inattesa", owner=", ".join(config.OWNERS)))
            else:
                w.p(t(lingua, "k.hn_link", owner=", ".join(config.OWNERS),
                      n=url_vista.rilevanti))

    w.p("")
    w.p(t(lingua, "k.eco"))
    eco = d.ecosystems
    if eco is None:
        w.p(t(lingua, "comune.non_raccolto"))
    else:
        for nome, vista in eco.repos or []:
            if vista is None or not vista.esito.ok:
                stato = -1 if vista is None else vista.esito.status
                if stato == 404:
                    w.p(t(lingua, "k.eco_404", nome=nome))
                else:
                    w.p(t(lingua, "k.eco_errore", nome=nome, status=stato,
                          msg="" if vista is None else vista.esito.messaggio))
                continue
            w.p(t(lingua, "k.eco_repo", nome=nome,
                  stelle=nd if vista.stelle is None else vista.stelle,
                  fork=nd if vista.fork is None else vista.fork,
                  issue=nd if vista.issue_aperte is None else vista.issue_aperte,
                  licenza=vista.licenza or nd,
                  data=data_solo(vista.sincronizzato)))
        p = eco.pacchetto
        if p is None and config.PYPI_PACKAGE == "":
            w.p(t(lingua, "k.eco_pkg_non_configurato"))
        elif p is None or not p.esito.ok:
            stato = -1 if p is None else p.esito.status
            nome_p = p.nome if p is not None and p.nome else config.PYPI_PACKAGE
            if stato == 404:
                w.p(t(lingua, "k.eco_pkg_404", nome=nome_p,
                      registro=config.ECOSYSTEMS_REGISTRY))
            else:
                w.p(t(lingua, "k.eco_pkg_errore", nome=nome_p,
                      registro=config.ECOSYSTEMS_REGISTRY, status=stato,
                      msg="" if p is None else p.esito.messaggio))
        else:
            versione = ("v" + p.ultima_versione) if p.ultima_versione else nd
            w.p(t(lingua, "k.eco_pkg", nome=p.nome or config.PYPI_PACKAGE,
                  registro=config.ECOSYSTEMS_REGISTRY, versione=versione,
                  data=data_solo(p.ultima_data),
                  versioni=nd if p.versioni is None else p.versioni,
                  pacchetti=(nd if p.dipendenti_pacchetti is None
                             else p.dipendenti_pacchetti),
                  repo=nd if p.dipendenti_repo is None else p.dipendenti_repo))

    w.p("")
    w.p(t(lingua, "k.ia"))
    arch = d.archive
    if arch is None:
        w.p(t(lingua, "comune.non_raccolto"))
    else:
        for vista in arch.viste or []:
            if not vista.esito.ok:
                w.p(t(lingua, "k.ia_errore", etichetta=vista.etichetta,
                      status=vista.esito.status))
                continue
            if vista.num_found is None:
                w.p(t(lingua, "k.ia_inattesa", etichetta=vista.etichetta))
                continue
            items = list(vista.items or [])
            if not items:
                w.p(t(lingua, "k.ia_item", etichetta=vista.etichetta,
                      n=vista.num_found))
                continue
            prima = items[0]
            w.p(t(lingua, "k.ia_top", etichetta=vista.etichetta,
                  n=vista.num_found, titolo=prima.titolo or nd,
                  data=data_solo(prima.data)))
            for item in items[1:]:
                w.p(t(lingua, "k.ia_top_coda", titolo=item.titolo or nd,
                      data=data_solo(item.data)))
        w.p(t(lingua, "k.ia_nota"))


def sezione_f(w, d, lingua=None):
    """F) SINTESI: testi dai cataloghi; d.azioni e' gia' pronta e qui si stampa.

    Usa d.statistiche (le chiavi STATS del monolite: stelle, fork, download,
    issue_aperte, pr_aperte, notifiche_totali, notifiche_unread) e d.esito_notifiche
    (fallback: d.notifiche.esito_accesso); statistiche assenti = zeri.
    """
    lingua = _lingua(lingua)
    st = d.statistiche or {}
    esito = d.esito_notifiche
    if esito is None and d.notifiche is not None:
        esito = d.notifiche.esito_accesso
    if esito is None:
        esito = "n/d"
    w.p("")
    w.p("=" * 78)
    w.p(t(lingua, "f.titolo"))
    w.p("=" * 78)
    w.p(t(lingua, "f.stelle", n=st.get("stelle", 0), repo=len(d.repos)))
    w.p(t(lingua, "f.fork", n=st.get("fork", 0)))
    w.p(t(lingua, "f.download", n=st.get("download", 0)))
    w.p(t(lingua, "f.issue", issue=st.get("issue_aperte", 0),
          pr=st.get("pr_aperte", 0)))
    w.p(t(lingua, "f.notifiche", totali=st.get("notifiche_totali", 0),
          unread=st.get("notifiche_unread", 0),
          esito=_esito_testo(esito, lingua)))
    w.p("")
    w.p(t(lingua, "f.richiede_azione"))
    if d.azioni:
        for a in d.azioni:
            w.p(t(lingua, "f.azione_si", azione=_testo_azione(a, lingua)))
    else:
        w.p(t(lingua, "f.azione_no"))


def render(data, writer, lingua=None):
    """Report completo sul writer: intestazione, A-J, sintesi F, chiusura a 3 righe.

    `lingua` None = config.REPORT_LANGUAGE (default "it"). Il writer resta
    aperto (lo chiude il chiamante).
    """
    from . import config

    lingua = _lingua(lingua)
    w = writer
    avvio = data.avvio if data.avvio is not None else datetime.datetime.now()
    cont = data.contatori if data.contatori is not None else Contatori()
    client = data.client_usato if data.client_usato is not None else "n/d"
    if data.notif_token_caratteri:
        notif = t(lingua, "intestazione.notif_presente",
                  n=data.notif_token_caratteri)
    else:
        notif = t(lingua, "intestazione.notif_assente")
    w.p(t(lingua, "intestazione.titolo"))
    w.p(t(lingua, "intestazione.data", data=avvio.strftime("%Y-%m-%d %H:%M")))
    w.p(t(lingua, "intestazione.client", client=client, sleep=config.SLEEP,
          timeout=config.TIMEOUT_SEC))
    w.p(t(lingua, "intestazione.token", caratteri=data.token_caratteri or 0,
          notif=notif))
    sezione_a(w, data, lingua)
    sezione_b(w, data, lingua)
    sezione_c(w, data, lingua)
    sezione_d(w, data, lingua)
    sezione_e(w, data, lingua)
    sezione_f(w, data, lingua)
    sezione_g(w, data, lingua)
    sezione_h(w, data, lingua)
    sezione_i(w, data, lingua)
    sezione_j(w, data, lingua)
    sezione_k(w, data, lingua)
    w.p("")
    w.p(t(lingua, "chiusura.rate_limit", remaining=cont.rate_remaining,
          limit=cont.rate_limit))
    w.p(t(lingua, "chiusura.chiamate", n=cont.chiamate))
    if getattr(writer, "path", ""):
        w.p(t(lingua, "chiusura.copia", percorso=writer.path))
