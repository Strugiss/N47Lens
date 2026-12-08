# -*- coding: utf-8 -*-
"""Viste GitHub, sezione A (F1): anagrafica, issue/PR, release, traffico, ultimo commit.

Estratto 1:1 dalla sezione A del monolite Archivio\\PublishMonitor_v3_20260916.py: stesse chiamate HTTP
(stessi URL, stessi parametri, stesso ordine), stessi campi. Nessuna stampa, nessun
globale: i testi del report restano nel renderer.

Contratto col client: `client` e' un n47lens.core.ClientHttp (o un finto
equivalente) che espone l'attributo `token` con il token GitHub principale letto
dal .env; il token non compare mai nelle viste.
"""

import datetime
import re
import statistics
from dataclasses import dataclass, field

from . import config
from .core import Esito, parse_dt


@dataclass
class RepoVista:
    esito: Esito
    stelle: int | None = None
    fork: int | None = None
    watchers: int | None = None
    push: str | None = None
    creato: str | None = None
    visibilita: str | None = None
    archiviato: bool | None = None


@dataclass
class IssueAperteVista:
    esito: Esito
    n_issue: int = 0
    n_pr: int = 0
    troncato: bool = False


@dataclass
class ReleaseVista:
    esito: Esito
    voci: list = field(default_factory=list)
    download_totali: int = 0
    date: list = field(default_factory=list)


@dataclass
class TrafficoVista:
    esito: Esito
    totali: int | None = None
    unici: int | None = None


@dataclass
class CommitVista:
    esito: Esito
    data: str | None = None
    messaggio: str | None = None


def _token(client):
    return getattr(client, "token", None)


def anagrafica(client, full):
    esito = client.get(config.GITHUB_API + "/repos/" + full, _token(client))
    vista = RepoVista(esito)
    if esito.ok and isinstance(esito.data, dict):
        data = esito.data
        vista.stelle = data.get("stargazers_count")
        vista.fork = data.get("forks_count")
        vista.watchers = data.get("subscribers_count")
        vista.push = data.get("pushed_at")
        vista.creato = data.get("created_at")
        vista.visibilita = data.get("visibility")
        vista.archiviato = data.get("archived")
    return vista


def issue_aperte(client, full):
    esito = client.get(config.GITHUB_API + "/repos/" + full + "/issues",
                       _token(client), {"state": "open", "per_page": 100})
    vista = IssueAperteVista(esito)
    if esito.ok and isinstance(esito.data, list):
        issues = esito.data
        vista.n_pr = sum(1 for i in issues if "pull_request" in i)
        vista.n_issue = len(issues) - vista.n_pr
        vista.troncato = len(issues) == 100
    return vista


def release(client, full):
    esito = client.get(config.GITHUB_API + "/repos/" + full + "/releases",
                       _token(client), {"per_page": 100})
    vista = ReleaseVista(esito)
    if esito.ok and isinstance(esito.data, list):
        rels = esito.data
        vista.date = [r.get("published_at") for r in rels if r.get("published_at")]
        tot = 0
        for r in rels:
            dl = sum(a.get("download_count", 0) for a in r.get("assets", []) or [])
            tot += dl
            vista.voci.append((r.get("tag_name"), r.get("published_at"),
                               len(r.get("assets", []) or []), dl))
        vista.download_totali = tot
    return vista


def traffico(client, full, tipo):
    esito = client.get(config.GITHUB_API + "/repos/" + full + "/traffic/" + tipo,
                       _token(client), {"per": "day"})
    vista = TrafficoVista(esito)
    if esito.ok and isinstance(esito.data, dict):
        vista.totali = esito.data.get("count")
        vista.unici = esito.data.get("uniques")
    return vista


def ultimo_commit(client, full):
    esito = client.get(config.GITHUB_API + "/repos/" + full + "/commits",
                       _token(client), {"per_page": 1})
    vista = CommitVista(esito)
    if esito.ok and isinstance(esito.data, list) and esito.data:
        commit = esito.data[0].get("commit", {}) or {}
        vista.data = (commit.get("committer") or {}).get("date")
        vista.messaggio = ((commit.get("message") or "").splitlines() or [""])[0]
    return vista


@dataclass
class SottomissioneVista:
    esito: Esito
    titolo: str | None = None
    stato: str | None = None
    label: list = field(default_factory=list)
    creato: str | None = None
    aggiornato: str | None = None
    commenti: int | None = None
    esito_commenti: Esito | None = None
    commenti_letti: int = 0
    ultimi: list = field(default_factory=list)
    soglia_dt: str | None = None
    nuovi: int = 0


@dataclass
class MenzioniVista:
    termine: str | None = None
    ok_ricerca: bool = False
    errori: list = field(default_factory=list)
    totale: int = 0
    esterni_count: int = 0
    voci: list = field(default_factory=list)
    altri: int = 0


@dataclass
class WorkflowVista:
    esito: Esito
    nome: str | None = None
    path: str | None = None
    stato: str | None = None
    id: int | None = None


@dataclass
class RunVista:
    esito: Esito
    numero: int | None = None
    nome: str | None = None
    branch: str | None = None
    conclusione: str | None = None
    creato: str | None = None
    id: int | None = None


@dataclass
class JobFallitoVista:
    esito: Esito
    nome: str | None = None
    step: str | None = None
    id: int | None = None


def sottomissione(client, caso):
    """Vista della issue JOSS/pyOpenSci: caso = (nome, org, repo, num, soglia)."""
    _nome, org, repo, num, soglia = caso
    esito = client.get("%s/repos/%s/%s/issues/%d" % (config.GITHUB_API, org, repo, num),
                       _token(client))
    vista = SottomissioneVista(esito)
    if not (esito.ok and isinstance(esito.data, dict)):
        return vista
    iss = esito.data
    vista.titolo = iss.get("title")
    vista.stato = iss.get("state")
    vista.label = [label.get("name", "") for label in iss.get("labels", []) or []]
    vista.creato = iss.get("created_at")
    vista.aggiornato = iss.get("updated_at")
    vista.commenti = iss.get("comments")
    esito_c = client.get("%s/repos/%s/%s/issues/%d/comments" % (config.GITHUB_API, org, repo, num),
                         _token(client), {"per_page": 100})
    vista.esito_commenti = esito_c
    if not (esito_c.ok and isinstance(esito_c.data, list)):
        return vista
    cmts = esito_c.data
    vista.commenti_letti = len(cmts)
    soglia_dt = datetime.datetime.fromisoformat(soglia + "T00:00:00+00:00") + datetime.timedelta(days=1)
    vista.soglia_dt = soglia_dt.isoformat()
    for c in cmts:
        try:
            dt = datetime.datetime.fromisoformat(str(c.get("created_at")).replace("Z", "+00:00"))
        except Exception:
            dt = None
        if dt and dt >= soglia_dt:
            vista.nuovi += 1
    for c in reversed(cmts[-3:]):
        body = " ".join((c.get("body") or "").split())
        tronco = body[:160] + ("..." if len(body) > 160 else "")
        try:
            dt = datetime.datetime.fromisoformat(str(c.get("created_at")).replace("Z", "+00:00"))
        except Exception:
            dt = None
        nuovo = dt is not None and dt >= soglia_dt
        vista.ultimi.append((c.get("created_at"), (c.get("user") or {}).get("login", "-"),
                             tronco, nuovo))
    return vista


def menzioni(client, termine, owners=None):
    """Menzioni del termine (search issue+PR, esterni dedup, max 10 voci)."""
    owners = list(config.OWNERS if owners is None else owners)
    vista = MenzioniVista(termine=termine)
    esterni = []
    for suffisso in ("is:issue", "is:pull-request"):
        esito = client.get(config.GITHUB_API + "/search/issues", _token(client),
                           {"q": "%s %s" % (termine, suffisso), "per_page": 20,
                            "sort": "updated", "order": "desc"})
        if not esito.ok:
            vista.errori.append((suffisso, esito))
            continue
        vista.ok_ricerca = True
        items = (esito.data.get("items", []) or []) if isinstance(esito.data, dict) else []
        vista.totale += len(items)
        for i in items:
            fn = str(i.get("repository_url") or "").split("/repos/")[-1]
            if any(fn.lower().startswith((o + "/").lower()) for o in owners):
                continue
            tipo = "PR" if "pull_request" in i else "Issue"
            esterni.append((fn, tipo, i))
    vista.esterni_count = len(esterni)
    if not vista.ok_ricerca:
        return vista
    visti = set()
    for fn, tipo, i in esterni:
        chiave = (fn, i.get("number"))
        if chiave in visti:
            continue
        visti.add(chiave)
        if len(vista.voci) >= 10:
            break
        titolo = " ".join(str(i.get("title") or "").split())[:90]
        vista.voci.append((fn, tipo, i.get("number"), titolo, i.get("state"), i.get("updated_at")))
    vista.altri = len(visti) - len(vista.voci)
    return vista


def workflow(client, full):
    """Workflow del repo (lista). Su errore HTTP: lista con una vista segnaposto (nome None)."""
    esito = client.get("%s/repos/%s/actions/workflows" % (config.GITHUB_API, full),
                       _token(client), {"per_page": 100})
    if not esito.ok:
        return [WorkflowVista(esito)]
    viste = []
    for w in (esito.data.get("workflows", []) or []) if isinstance(esito.data, dict) else []:
        viste.append(WorkflowVista(esito, w.get("name"), w.get("path"), w.get("state"), w.get("id")))
    return viste


def run_recenti(client, full, wf_id, n=2):
    """Ultimi n run del workflow (lista). Su errore HTTP: vista segnaposto (nome None)."""
    esito = client.get("%s/repos/%s/actions/workflows/%s/runs" % (config.GITHUB_API, full, wf_id),
                       _token(client), {"per_page": n})
    if not esito.ok:
        return [RunVista(esito)]
    viste = []
    for r in (esito.data.get("workflow_runs", []) or []) if isinstance(esito.data, dict) else []:
        viste.append(RunVista(esito, r.get("run_number"), r.get("name"), r.get("head_branch"),
                              r.get("conclusion") or r.get("status"), r.get("created_at"), r.get("id")))
    return viste


def job_falliti(client, full, run_id):
    """Job in failure del run con il primo step fallito (lista). Errore HTTP: segnaposto."""
    esito = client.get("%s/repos/%s/actions/runs/%s/jobs" % (config.GITHUB_API, full, run_id),
                       _token(client), {"per_page": 100})
    if not esito.ok:
        return [JobFallitoVista(esito)]
    viste = []
    for j in (esito.data.get("jobs", []) or []) if isinstance(esito.data, dict) else []:
        if j.get("conclusion") != "failure":
            continue
        step_f = "-"
        for s in j.get("steps", []) or []:
            if s.get("conclusion") == "failure":
                step_f = s.get("name")
                break
        viste.append(JobFallitoVista(esito, j.get("name"), step_f, j.get("id")))
    return viste


def log_job(client, full, job_id):
    """Scarica il log del job (raw); None se il cap MAX_LOG e' raggiunto (nessuna chiamata)."""
    if not client.contatori.preleva_log():
        return None
    return client.get("%s/repos/%s/actions/jobs/%s/logs" % (config.GITHUB_API, full, job_id),
                      _token(client), raw_text=True)


def primo_errore(testo):
    """Primo errore dal log: ##[error], poi riga error/failed/failure, altrimenti ultima riga."""
    if not isinstance(testo, str):
        return "(log non testuale)"
    if len(testo) > 2000000:
        testo = testo[:2000000]
    for riga in testo.splitlines():
        r = riga.strip()
        if "##[error]" in r:
            return r.replace("##[error]", "").strip()[:200]
    for riga in testo.splitlines():
        r = riga.strip()
        if re.search(r"(?i)^(error|failed|failure)\b", r) or "Error:" in r or "FAILED" in r:
            return r[:200]
    righe = [r.strip() for r in testo.splitlines() if r.strip()]
    return righe[-1][:200] if righe else "(log vuoto)"


@dataclass
class NotificheVista:
    esito: Esito | None = None
    esito_accesso: str | None = None
    totale: int = 0
    non_lette: int = 0
    voci: list = field(default_factory=list)


@dataclass
class BusFactorVista:
    n: int = 0
    parziale: bool = False
    top_login: str | None = None
    top_commit: int = 0
    top_quota: float = 0.0


@dataclass
class FrequenzaVista:
    n: int = 0
    media_sec: float | None = None
    min_sec: float | None = None
    max_sec: float | None = None


@dataclass
class ChaossVista:
    esito: Esito | None = None
    bus_factor: BusFactorVista = field(default_factory=BusFactorVista)
    frequenza: FrequenzaVista = field(default_factory=FrequenzaVista)
    esito_issue: Esito | None = None
    totali: int = 0
    chiuse: int = 0
    closure_ratio: float | None = None
    parziale: bool = False
    campione: int = 0
    tempo_mediano_sec: float | None = None
    senza_risposta: int = 0
    prima_num: int | None = None
    prima_data: str | None = None
    prima_titolo: str | None = None
    prima_tempo_sec: float | None = None


def notifiche(client, token_notif):
    """Notifiche GitHub con token dedicato; voci ordinate come nel monolite.

    esito_accesso in {"assente", "OK", "HTTP <stato>", "risposta inattesa"};
    voci = (stato, tipo, titolo troncato a 80, repo, updated_at) dal piu recente.
    """
    vista = NotificheVista()
    if not token_notif:
        vista.esito_accesso = "assente"
        return vista
    esito = client.get(config.GITHUB_API + "/notifications", token_notif,
                       {"all": "true", "per_page": 50})
    vista.esito = esito
    if esito.status in (401, 403):
        vista.esito_accesso = "HTTP %d" % esito.status
        return vista
    if esito.status != 200:
        vista.esito_accesso = "HTTP %s" % esito.status
        return vista
    if not isinstance(esito.data, list):
        vista.esito_accesso = "risposta inattesa"
        return vista
    vista.esito_accesso = "OK"
    vista.totale = len(esito.data)
    unread = [n for n in esito.data if n.get("unread")]
    vista.non_lette = len(unread)
    if not esito.data:
        return vista
    ordinate = sorted(esito.data, key=lambda n: n.get("updated_at") or "", reverse=True)
    for n in ordinate:
        repo = (n.get("repository") or {}).get("full_name", "-")
        subj = n.get("subject") or {}
        titolo = " ".join(str(subj.get("title") or "").split())[:80]
        vista.voci.append(("NUOVA" if n.get("unread") else "letta", subj.get("type"),
                           titolo, repo, n.get("updated_at")))
    return vista


def bus_factor(contributors):
    """Bus factor grezzo (pura): n=0 se la lista e' vuota, top e quota del primo."""
    vista = BusFactorVista()
    if not contributors:
        return vista
    vista.n = len(contributors)
    tot_c = sum(int(c.get("contributions") or 0) for c in contributors) or 1
    top = max(contributors, key=lambda c: int(c.get("contributions") or 0))
    vista.top_login = top.get("login")
    vista.top_commit = int(top.get("contributions") or 0)
    vista.top_quota = 100.0 * vista.top_commit / tot_c
    vista.parziale = vista.n == 100
    return vista


def frequenza_release(date):
    """Frequenza release da date ISO (pura): con meno di 2 date valide resta n/d."""
    vista = FrequenzaVista()
    if not date:
        return vista
    date_rel = sorted(d for d in (parse_dt(x) for x in date) if d)
    vista.n = len(date_rel)
    if len(date_rel) < 2:
        return vista
    delta = [(date_rel[i + 1] - date_rel[i]).total_seconds() for i in range(len(date_rel) - 1)]
    vista.media_sec = sum(delta) / len(delta)
    vista.min_sec = min(delta)
    vista.max_sec = max(delta)
    return vista


def chaoss(client, full, date_release):
    """CHAOSS-lite: bus factor, frequenza release, closure ratio, tempi issue.

    closure_ratio in percentuale; campione di MAX_ISSUE_CAMPIONE issue create
    per prime; senza_risposta = issue del campione senza commenti di altri.
    """
    vista = ChaossVista()
    esito_c = client.get(config.GITHUB_API + "/repos/" + full + "/contributors",
                         _token(client), {"per_page": 100})
    vista.esito = esito_c
    if esito_c.ok and isinstance(esito_c.data, list) and esito_c.data:
        vista.bus_factor = bus_factor(esito_c.data)
    vista.frequenza = frequenza_release(date_release or [])
    esito_i = client.get(config.GITHUB_API + "/repos/" + full + "/issues",
                         _token(client), {"state": "all", "per_page": 100,
                                          "sort": "created", "direction": "asc"})
    vista.esito_issue = esito_i
    if not (esito_i.ok and isinstance(esito_i.data, list)):
        return vista
    iss = [i for i in esito_i.data if "pull_request" not in i]
    if not iss:
        return vista
    vista.totali = len(iss)
    vista.chiuse = sum(1 for i in iss if i.get("state") == "closed")
    vista.closure_ratio = 100.0 * vista.chiuse / vista.totali
    vista.parziale = vista.totali == 100
    campione = iss[:config.MAX_ISSUE_CAMPIONE]
    vista.campione = len(campione)
    tempi = {}
    for i in campione:
        num = i.get("number")
        autore = (i.get("user") or {}).get("login")
        esito_cm = client.get("%s/repos/%s/issues/%s/comments" % (config.GITHUB_API, full, num),
                              _token(client), {"per_page": 100})
        if not (esito_cm.ok and isinstance(esito_cm.data, list)):
            continue
        prima = None
        for c in esito_cm.data:
            if (c.get("user") or {}).get("login") != autore:
                prima = c
                break
        if prima is None:
            vista.senza_risposta += 1
            continue
        t0 = parse_dt(i.get("created_at"))
        t1 = parse_dt(prima.get("created_at"))
        if t0 and t1:
            tempi[num] = (t1 - t0).total_seconds()
    if tempi:
        vista.tempo_mediano_sec = statistics.median(tempi.values())
    prima_iss = iss[0]
    vista.prima_num = prima_iss.get("number")
    vista.prima_data = prima_iss.get("created_at")
    vista.prima_titolo = " ".join(str(prima_iss.get("title") or "").split())[:70]
    if vista.prima_num in tempi:
        vista.prima_tempo_sec = tempi[vista.prima_num]
    return vista
