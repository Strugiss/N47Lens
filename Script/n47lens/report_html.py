# -*- coding: utf-8 -*-
"""Report HTML del run (F3-F4): pagina unica di sola lettura dalla ReportData.

Zero rete, zero dipendenze (solo stdlib), nessuna stampa: costruisce l'HTML dalla
sola ReportData con CSS inline e badge semantici, con l'aspetto del mockup approvato
Documenti\\mockup\\mockup_report_html.html. Sezioni A-K nell'ordine del report
testuale, indice con pallini di stato, un unico `<details>` nella sezione A. Ogni
stringa utente passa da `i18n.t_html` (catalogo HTML IT/EN) e ogni valore dinamico
è un parametro escapato da `t_html`; il troncamento avviene prima dell'escape.
Nessuna risorsa esterna: i font sono quelli di sistema del CSS. `report.py` resta
l'unico autore del report testuale: qui il testo non cambia di un byte.

API: `costruisci_html(data, path=None, lingua=None) -> str` (pura) e
`render_html(data, path, lingua=None)` (scrive utf-8 con newline LF e ritorna la
stringa scritta; unico errore previsto: OSError). `lingua=None` usa
`config.REPORT_LANGUAGE` (default `en`).
"""

import html

try:
    from . import __version__ as _VERSIONE
except ImportError:
    _VERSIONE = "F3-F4"

from . import config
from .github_api import primo_errore
from .i18n import lingua_valida, t_html
from .report import _testo_azione, data_solo, fmt_date, fmt_durata

_CSS = """  :root{
    /* STANDARD_VISIVO — variante chiara (documenti/report, §5) */
    --bg:#f7f6f2;
    --card:#ffffff;
    --bordo:rgba(12,30,54,0.15);
    --testo:#1a1a1a;
    --muted:#4a4a4a;
    --ambra:#f0b429;
    --ambra-testo:#8a6118;
    --ambra-tenue:rgba(240,180,41,0.16);
    --brass:#b87333;
    --blu:#5ba3e6;
    --blu-testo:#3a82c4;
    --verde:#1a9e1a;
    --verde-tenue:rgba(26,158,26,0.10);
    --rosso:#b42318;           /* deroga semantica motivata: errore (non in palette) */
    --rosso-tenue:rgba(180,35,24,0.08);
    --neutro-tenue:rgba(12,30,54,0.06);
    --radius:12px;
    --font-head:'Orbitron','Inter','Segoe UI',sans-serif;
    --font-body:'Inter','Open Sans','Segoe UI',sans-serif;
    --font-mono:'Share Tech Mono','Consolas','Courier New',monospace;
  }
  *{box-sizing:border-box}
  html{scroll-behavior:smooth}
  body{margin:0;background:var(--bg);color:var(--testo);font-family:var(--font-body);font-weight:300;font-size:15px;line-height:1.55}
  a{color:var(--blu-testo);text-decoration:none}
  a:hover{text-decoration:underline}

  .topbar{background:var(--card);border-bottom:2px solid var(--ambra);padding:14px 28px;
    display:flex;align-items:center;gap:16px;flex-wrap:wrap}
  .brand{font-family:var(--font-head);font-weight:900;letter-spacing:2px;font-size:17px}
  .brand .punto{color:var(--ambra)}
  .brand small{display:block;font-family:var(--font-body);font-weight:600;letter-spacing:.6px;
    font-size:11px;color:var(--muted);text-transform:uppercase}
  .spazio{flex:1}
  .sigillo{font-family:var(--font-mono);font-size:12px;color:var(--ambra-testo);
    background:var(--ambra-tenue);border:1px solid var(--ambra);border-radius:var(--radius);padding:3px 10px}

  main{max-width:1060px;margin:0 auto;padding:26px 22px 40px}

  .hero h1{font-family:var(--font-head);font-weight:700;font-size:23px;letter-spacing:.5px;margin:6px 0 4px}
  .hero p{margin:2px 0;color:var(--muted)}
  .meta{font-family:var(--font-mono);font-size:13px;margin-top:10px;color:var(--muted)}
  .meta b{color:var(--testo);font-weight:400}

  /* Riquadro "RICHIEDE AZIONE?" con semaforo */
  .azione{display:flex;gap:16px;align-items:flex-start;background:var(--card);border:1px solid var(--bordo);
    border-left:6px solid var(--ambra);border-radius:var(--radius);padding:14px 18px;margin:20px 0 8px}
  .azione .semaforo{width:16px;height:16px;border-radius:50%;background:var(--ambra);
    box-shadow:0 0 8px rgba(240,180,41,.6);margin-top:3px;flex:0 0 auto}
  .azione h2{font-size:15px;margin:0 0 4px;font-family:var(--font-body);font-weight:700;text-transform:uppercase;letter-spacing:1px}
  .azione ul{margin:4px 0 0;padding-left:18px}
  .azione li{margin:2px 0}
  .azione .tag{font-family:var(--font-mono);font-size:12px;border-radius:8px;padding:1px 8px;border:1px solid}
  .tag-att{background:var(--ambra-tenue);border-color:var(--ambra);color:var(--ambra-testo)}
  .tag-err{background:var(--rosso-tenue);border-color:var(--rosso);color:var(--rosso)}
  .azione.ok{border-left-color:var(--verde)}
  .azione.mid{border-left-color:var(--ambra)}
  .azione.err{border-left-color:var(--rosso)}
  .azione .semaforo.ok{background:var(--verde);box-shadow:0 0 8px rgba(26,158,26,.6)}
  .azione .semaforo.mid{background:var(--ambra)}
  .azione .semaforo.err{background:var(--rosso);box-shadow:0 0 8px rgba(180,35,24,.6)}

  /* KPI */
  .kpi{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px;margin:16px 0 22px}
  .kpi .voce{background:var(--card);border:1px solid var(--bordo);border-radius:var(--radius);padding:10px 14px}
  .kpi .val{font-family:var(--font-mono);font-size:24px;color:var(--testo)}
  .kpi .lab{font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.8px}
  .kpi .voce.ok{border-top:3px solid var(--verde)}
  .kpi .voce.mid{border-top:3px solid var(--ambra)}

  /* Indice */
  .indice{background:var(--card);border:1px solid var(--bordo);border-radius:var(--radius);padding:12px 18px;margin-bottom:26px}
  .indice h2{font-size:12px;text-transform:uppercase;letter-spacing:1.4px;color:var(--muted);margin:0 0 8px}
  .indice ul{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:6px 18px}
  .indice li{font-family:var(--font-mono);font-size:13px}
  .pallino{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:7px;vertical-align:1px}
  .p-ok{background:var(--verde)}
  .p-mid{background:var(--ambra)}
  .p-err{background:var(--rosso)}
  .p-neutro{background:rgba(12,30,54,0.28)}

  /* Sezioni */
  section.sez{margin:0 0 22px}
  .sez > header{display:flex;align-items:center;gap:12px;border-bottom:1px solid var(--bordo);padding-bottom:8px;margin-bottom:12px}
  .sez .lettera{font-family:var(--font-head);font-weight:900;font-size:14px;background:var(--ambra);
    color:#101014;border-radius:10px;padding:4px 11px}
  .sez h2{font-size:17px;font-weight:700;margin:0}
  .sez .stato{margin-left:auto;font-family:var(--font-mono);font-size:12px;color:var(--muted)}
  .badge{display:inline-block;font-family:var(--font-mono);font-size:12px;border-radius:8px;padding:1px 9px;border:1px solid}
  .b-ok{background:var(--verde-tenue);border-color:var(--verde);color:#1a1a1a}
  .b-mid{background:var(--ambra-tenue);border-color:var(--ambra);color:var(--ambra-testo)}
  .b-err{background:var(--rosso-tenue);border-color:var(--rosso);color:var(--rosso)}
  .b-neutro{background:var(--neutro-tenue);border-color:var(--bordo);color:var(--muted)}

  .card{background:var(--card);border:1px solid var(--bordo);border-radius:var(--radius);padding:14px 18px;margin-bottom:12px}
  .card h3{margin:0 0 8px;font-size:14px;font-weight:700}
  .card h3 .mono{font-family:var(--font-mono);font-weight:400;color:var(--muted);font-size:13px}

  table{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--bordo);
    border-radius:var(--radius);overflow:hidden;font-size:14px}
  th{font-family:var(--font-mono);font-weight:400;font-size:12px;text-transform:uppercase;letter-spacing:.6px;
    text-align:left;color:var(--muted);background:var(--neutro-tenue);padding:8px 10px;border-bottom:1px solid var(--bordo)}
  td{padding:7px 10px;border-bottom:1px solid var(--bordo);vertical-align:top}
  tr:last-child td{border-bottom:none}
  td.num,th.num{font-family:var(--font-mono);text-align:right}
  td.nome{font-weight:600}
  .dim{color:var(--muted);font-size:13px}
  .mono{font-family:var(--font-mono)}

  ul.lista{margin:6px 0 0;padding-left:18px}
  ul.lista li{margin:3px 0}
  .nuovo{font-family:var(--font-mono);font-size:11.5px;color:#101014;background:var(--ambra);
    border-radius:6px;padding:0 6px;margin-left:6px}
  .chiusa{color:var(--muted)}

  details{background:var(--card);border:1px solid var(--bordo);border-radius:var(--radius);
    padding:8px 14px;margin-bottom:8px}
  details summary{cursor:pointer;font-weight:600;font-size:14px}
  details[open] summary{margin-bottom:6px}
  details .dim{margin:4px 0}

  .totale{font-family:var(--font-mono);font-size:14px;background:var(--ambra-tenue);
    border:1px solid var(--ambra);border-radius:var(--radius);padding:8px 14px;margin-top:10px}
  .nota{font-size:13px;color:var(--muted);margin-top:8px}
  .errore-riga{color:var(--rosso)}
  .rate-riga{color:var(--ambra-testo)}

  footer{border-top:1px solid var(--bordo);margin-top:34px;padding-top:14px;
    font-family:var(--font-mono);font-size:12.5px;color:var(--muted)}
  footer .riga{margin:3px 0}
  .firma{border-top:1px solid var(--bordo);margin-top:14px;padding-top:8px;font-family:var(--font-mono);
    font-size:11.5px;color:var(--muted)}
  @media print{
    body{background:#ffffff}
    .kpi .voce,table,.card,details,.azione{break-inside:avoid}
  }"""


# ---------------------------------------------------------------- helper di base

def _esc(valore):
    """Escape obbligatorio (quote=True) di ogni valore dinamico; None -> stringa vuota."""
    if valore is None:
        return ""
    return html.escape(str(valore), quote=True)


def _nd(lingua):
    """Segnaposto «dato assente» nella lingua del report."""
    return t_html(lingua, "html.nd")


def _o_nd(valore, lingua):
    """Valore dinamico o segnaposto «n/d»; il chiamante lo passa a `t_html`."""
    if valore is None or str(valore) == "":
        return _nd(lingua)
    return valore


def _testo(valore, lingua):
    """Escape con fallback «n/d» per i campi assenti."""
    return _esc(valore) or _nd(lingua)


def _taglia(valore, n):
    """Tronca a n caratteri (prima dell'escape, per non spezzare entita' HTML)."""
    testo = "" if valore is None else str(valore)
    return testo[:n] + ("..." if len(testo) > n else "")


def _dato(esito, valore, lingua):
    """Cella da un esito: valore escapato se ok, «n/d» neutro senza dato, rosso se errore."""
    if esito is None or not esito.ok:
        return '<span class="errore-riga">%s</span>' % _nd(lingua)
    if valore is None:
        return _nd(lingua)
    return _esc(valore)


def _badge(classe, testo):
    """Badge: `testo` e' HTML fidato (t_html o valore gia' escapato dal chiamante)."""
    return '<span class="badge %s">%s</span>' % (classe, testo)


def _pallino(chiave):
    return '<span class="pallino p-%s"></span>' % chiave


def _stato_sezione(esiti, lingua, non_eseguita=False, parziale=False,
                   solo_404_neutro=False):
    """Stato deterministico di sezione: ok/mid/err/neutro + etichetta badge."""
    esiti = [e for e in esiti if e is not None]
    if non_eseguita:
        return "neutro", t_html(lingua, "html.stato.non_raccolta")
    if any(e.status == 429 for e in esiti):
        return "mid", t_html(lingua, "html.stato.rate_limit")
    errori = [e for e in esiti if e.status != 200]
    if solo_404_neutro:
        errori = [e for e in errori if e.status != 404]
    if errori:
        return "err", t_html(lingua, "html.stato.errore_http",
                             status=errori[0].status)
    if parziale:
        return "mid", t_html(lingua, "html.stato.parziale")
    if any(e.status == 404 for e in esiti):
        return "neutro", t_html(lingua, "html.stato.non_indicizzato")
    return "ok", t_html(lingua, "html.stato.ok")


def _tabella(headers, righe):
    """Tabella HTML: headers = [(html_fidato, classe)], righe = [[(html, classe)]].

    Header e celle arrivano gia' tradotti/escapati dai chiamanti; qui si
    aggiungono solo i tag.
    """
    thead = "".join(
        ('<th class="%s">%s</th>' % (cls, testo)) if cls else ("<th>%s</th>" % testo)
        for testo, cls in headers)
    corpo = []
    for riga in righe:
        celle = []
        for valore, cls in riga:
            if cls:
                celle.append('<td class="%s">%s</td>' % (cls, valore))
            else:
                celle.append("<td>%s</td>" % valore)
        corpo.append("<tr>" + "".join(celle) + "</tr>")
    return ('<table>\n<thead><tr>%s</tr></thead>\n<tbody>\n%s\n</tbody>\n</table>'
            % (thead, "\n".join(corpo)))


def _card(titolo, corpo, bordo=None):
    """Card: titolo gia' HTML (escapato dal chiamante), bordo «ambra»/«rosso» opzionale."""
    stile = ' style="border-left:6px solid var(--%s)"' % bordo if bordo else ""
    return '<div class="card"%s>\n<h3>%s</h3>\n%s\n</div>' % (stile, titolo, corpo)


def _griglia_kpi(voci, lingua):
    """Griglia KPI: voci = [(valore, etichetta_html_fidata, classe «ok»/«mid»/None)]."""
    celle = []
    for valore, etichetta, classe in voci:
        cls = "voce" + (" " + classe if classe else "")
        mostrato = _nd(lingua) if valore is None else _esc(valore)
        celle.append('<div class="%s"><div class="val">%s</div><div class="lab">%s</div></div>'
                     % (cls, mostrato, etichetta))
    return '<div class="kpi">\n%s\n</div>' % "\n".join(celle)


def _esito_notifiche(data):
    if data.esito_notifiche is not None:
        return data.esito_notifiche
    if data.notifiche is not None:
        return data.notifiche.esito_accesso
    return None


# ---------------------------------------------------------------- testata e azioni

def _header(lingua):
    return ('<div class="topbar">\n'
            '<div class="brand"><span class="punto">●</span> %s</div>\n'
            '<div class="spazio"></div>\n'
            '<div class="sigillo">%s</div>\n'
            '</div>' % (t_html(lingua, "html.brand"),
                        t_html(lingua, "html.sigillo")))


def _hero(data, lingua):
    avvio = data.avvio.strftime("%Y-%m-%d %H:%M") if data.avvio is not None else _nd(lingua)
    contatori = data.contatori
    chiamate = contatori.chiamate if contatori is not None else _nd(lingua)
    durata = fmt_durata(data.durata_sec, lingua)
    return ('<div class="hero">\n'
            '<h1>%s</h1>\n'
            '<p>%s</p>\n'
            '<div class="meta"><b>%s</b> %s %s &nbsp;·&nbsp; '
            '<b>%s</b> %s &nbsp;·&nbsp; <b>%s</b> %s &nbsp;·&nbsp; '
            '<b>%s</b> %s &nbsp;·&nbsp; <b>%s</b> %s</div>\n'
            '</div>' % (
                t_html(lingua, "html.hero.titolo"),
                t_html(lingua, "html.hero.fonti"),
                t_html(lingua, "html.hero.esecuzione"), _esc(avvio),
                t_html(lingua, "html.hero.locale"),
                t_html(lingua, "html.hero.durata"), _esc(durata),
                t_html(lingua, "html.hero.versione"),
                _esc(data.versione) or _nd(lingua),
                t_html(lingua, "html.hero.client"),
                _esc(data.client_usato) or _nd(lingua),
                t_html(lingua, "html.hero.chiamate"), _esc(chiamate)))


def _tag_azione(azione):
    """Tag del riquadro azioni: 401/403 rosso, 429 ambra, CI falliti rosso, altro ambra."""
    for codice in ("401", "403"):
        if codice in azione:
            return "tag-err", codice
    if "429" in azione:
        return "tag-att", "429"
    if "falliti" in azione:
        return "tag-err", "CI"
    return "tag-att", "!"


def _riquadro_azioni(azioni, lingua):
    """Riquadro «RICHIEDE AZIONE?»: verde se lista vuota, ambra altrimenti, rosso se grave."""
    azioni = list(azioni or [])
    grave = any(("HTTP 403" in a or "HTTP 401" in a or "falliti" in a) for a in azioni)
    if not azioni:
        chiave, titolo = "ok", t_html(lingua, "html.azione.titolo_no")
    elif grave:
        chiave = "err"
        titolo = t_html(lingua, "html.azione.titolo_si", n=len(azioni))
    else:
        chiave = "mid"
        titolo = t_html(lingua, "html.azione.titolo_si", n=len(azioni))
    voci = ""
    if azioni:
        lis = []
        for azione in azioni:
            classe, etichetta = _tag_azione(azione)
            lis.append('<li><span class="tag %s">%s</span> %s</li>'
                       % (classe, _esc(etichetta), _esc(_testo_azione(azione, lingua))))
        voci = "<ul>%s</ul>" % "".join(lis)
    return ('<div class="azione %s">\n<div class="semaforo %s" title="%s"></div>\n'
            '<div>\n<h2>%s</h2>\n%s\n</div>\n</div>\n'
            '<p class="nota">%s</p>' % (
                chiave, chiave, t_html(lingua, "html.azione.tooltip"), titolo, voci,
                t_html(lingua, "html.azione.nota")))


def _kpi_testa(data, lingua):
    """KPI in testa: stelle, fork, download release/PyPI/Zenodo, notifiche, rate limit."""
    st = data.statistiche or {}
    zen = data.zenodo
    pypi = data.pypi_complessivo
    if pypi is not None and pypi.esito.ok and isinstance(pypi.esito.data, dict):
        pypi_dl = pypi.totale
    else:
        pypi_dl = None
    zen_dl = zen.tot_download if zen is not None else None
    notif = st.get("notifiche_totali") if _esito_notifiche(data) == "OK" else None
    if data.contatori is not None:
        rate = "%s/%s" % (data.contatori.rate_remaining, data.contatori.rate_limit)
    else:
        rate = None
    voci = [
        (st.get("stelle", 0), t_html(lingua, "html.kpi.stelle", n=len(data.repos)),
         "ok" if data.repos else "mid"),
        (st.get("fork", 0), t_html(lingua, "html.kpi.fork"), "ok"),
        (st.get("download", 0), t_html(lingua, "html.kpi.download_release"), "ok"),
        (pypi_dl, t_html(lingua, "html.kpi.download_pypi"),
         "ok" if pypi_dl is not None else "mid"),
        (zen_dl, t_html(lingua, "html.kpi.download_zenodo"),
         "ok" if zen_dl is not None else "mid"),
        (notif, t_html(lingua, "html.kpi.notifiche"),
         "ok" if notif is not None else "mid"),
        (rate, t_html(lingua, "html.kpi.rate"),
         "ok" if rate is not None else "mid"),
    ]
    return _griglia_kpi(voci, lingua)


# ---------------------------------------------------------------- sezioni A-K

def _sez_a(data, lingua):
    """A) Traffico repo: tabella 9 colonne + unico <details> release/commit."""
    esiti = []
    parziale = False
    righe = []
    dettagli = []
    for repo in data.repos:
        ana, iss, rel = repo.anagrafica, repo.issue, repo.release
        vis, clo, com = repo.views, repo.clones, repo.commit
        esiti.extend([ana.esito, iss.esito, rel.esito, vis.esito, clo.esito, com.esito])
        parziale = parziale or bool(getattr(iss, "troncato", False))
        views = ("%s / %s" % (vis.totali, vis.unici)
                 if (vis.esito.ok and vis.totali is not None and vis.unici is not None) else None)
        clones = ("%s / %s" % (clo.totali, clo.unici)
                  if (clo.esito.ok and clo.totali is not None and clo.unici is not None) else None)
        push = fmt_date(ana.push) if ana.push else None
        righe.append([
            (_esc(repo.nome), "nome"),
            (_dato(ana.esito, ana.stelle, lingua), "num"),
            (_dato(ana.esito, ana.fork, lingua), "num"),
            (_dato(iss.esito, iss.n_issue if iss.esito.ok else None, lingua), "num"),
            (_dato(iss.esito, iss.n_pr if iss.esito.ok else None, lingua), "num"),
            (_dato(vis.esito, views, lingua), "num"),
            (_dato(clo.esito, clones, lingua), "num"),
            (_dato(rel.esito, len(rel.voci) if rel.esito.ok else None, lingua), "num"),
            (_dato(ana.esito, push, lingua), "mono dim"),
        ])
        if rel.esito.ok and rel.voci:
            tags = [t_html(lingua, "html.a.release_tag",
                           tag=_o_nd(tag, lingua), data=data_solo(pubblicata))
                    for tag, pubblicata, _n, _d in rel.voci[:8]]
            testo_rel = (t_html(lingua, "html.a.release_n", n=len(rel.voci))
                         + ": " + ", ".join(tags))
            if len(rel.voci) > 8:
                testo_rel += t_html(lingua, "html.a.release_coda")
            testo_rel += t_html(lingua, "html.a.release_download", n=rel.download_totali)
        elif rel.esito.ok:
            testo_rel = t_html(lingua, "html.a.release_nessuna")
        else:
            testo_rel = t_html(lingua, "html.a.release_errore", status=rel.esito.status)
        if com.esito.ok and com.data:
            testo_com = t_html(lingua, "html.a.commit", data=fmt_date(com.data),
                               messaggio=_o_nd(_taglia(com.messaggio, 70), lingua))
        elif com.esito.ok:
            testo_com = t_html(lingua, "html.a.commit_nessuno")
        else:
            testo_com = t_html(lingua, "html.a.commit_errore", status=com.esito.status)
        dettagli.append(
            '<div class="dim"><b class="mono">%s</b> — %s%s%s</div>'
            % (_esc(repo.nome), testo_rel, t_html(lingua, "html.a.ultimo_commit"),
               testo_com))
    if data.repos:
        corpo = _tabella([(t_html(lingua, "html.a.tabella.repo"), None),
                          (t_html(lingua, "html.a.tabella.stelle"), "num"),
                          (t_html(lingua, "html.a.tabella.fork"), "num"),
                          (t_html(lingua, "html.a.tabella.issue"), "num"),
                          (t_html(lingua, "html.a.tabella.pr"), "num"),
                          (t_html(lingua, "html.a.tabella.views"), "num"),
                          (t_html(lingua, "html.a.tabella.clones"), "num"),
                          (t_html(lingua, "html.a.tabella.release"), "num"),
                          (t_html(lingua, "html.a.tabella.push"), None)], righe)
        corpo += ('<p class="nota">%s</p>' % t_html(lingua, "html.a.nota"))
        corpo += ('\n<details>\n<summary>%s</summary>\n%s\n</details>'
                  % (t_html(lingua, "html.a.dettaglio", n=len(data.repos)),
                     "\n".join(dettagli)))
    else:
        corpo = '<p class="nota">%s</p>' % t_html(lingua, "html.a.nessun_repo")
    return _stato_sezione(esiti, lingua, non_eseguita=not data.repos,
                          parziale=parziale), corpo


def _stato_sottomissione(vista, lingua):
    """Badge del caso JOSS/pyOpenSci: aperta/in attesa ambra, chiusa/rifiutata rossa."""
    if vista.stato == "open":
        return "mid", t_html(lingua, "html.b.stato_aperta")
    etichette = [str(label).lower() for label in (vista.label or [])]
    if "rejected" in etichette or "rifiutata" in etichette:
        return "err", t_html(lingua, "html.b.stato_rifiutata")
    return "err", t_html(lingua, "html.b.stato_chiusa")


def _sez_b(data, lingua):
    """B) Sottomissioni: una card per caso, tag NUOVO sui commenti oltre soglia."""
    esiti = []
    cards = []
    for caso in data.sottomissioni:
        v = caso.vista
        esiti.append(v.esito)
        if v.esito_commenti is not None:
            esiti.append(v.esito_commenti)
        intest = ('%s — <span class="mono">%s/%s#%d</span>'
                  % (_esc(caso.nome), _esc(caso.org), _esc(caso.repo), caso.num))
        if not v.esito.ok:
            cards.append(_card(intest, t_html(
                lingua, "html.b.errore_issue", status=v.esito.status,
                msg=_o_nd(v.esito.messaggio, lingua))))
            continue
        chiave, etichetta = _stato_sottomissione(v, lingua)
        intest += " &nbsp;" + _badge("b-" + chiave, etichetta)
        label = ", ".join(v.label) or t_html(lingua, "html.b.label_nessuna")
        corpo = ('<p class="dim" style="margin:0 0 6px">%s</p>'
                 % t_html(lingua, "html.b.meta",
                          titolo=_o_nd(_taglia(v.titolo, 110), lingua),
                          creato=fmt_date(v.creato),
                          aggiornato=fmt_date(v.aggiornato),
                          commenti=_o_nd(v.commenti, lingua), label=label))
        ec = v.esito_commenti
        if ec is not None and ec.ok and isinstance(ec.data, list):
            if v.commenti_letti == 0:
                corpo += '<p class="nota">%s</p>' % t_html(
                    lingua, "html.b.commenti_nessuno")
            else:
                lis = []
                for creata, login, tronco, nuovo in v.ultimi:
                    tag = ('<span class="nuovo">%s</span>'
                           % t_html(lingua, "html.b.nuovo")) if nuovo else ""
                    lis.append('<li><span class="mono">%s</span> — %s: <em>%s</em>%s</li>'
                               % (_esc(fmt_date(creata)),
                                  _esc(_o_nd(login, lingua)), _esc(tronco), tag))
                corpo += '<ul class="lista">%s</ul>' % "".join(lis)
            corpo += ('<p class="nota">%s</p>' % t_html(
                lingua, "html.b.commenti_soglia", soglia=data_solo(v.soglia_dt),
                nuovi=_o_nd(v.nuovi, lingua)))
        else:
            stato = ec.status if ec is not None else -1
            messaggio = ec.messaggio if ec is not None else ""
            corpo += ('<p class="nota errore-riga">%s</p>' % t_html(
                lingua, "html.b.commenti_errore", status=stato, msg=messaggio))
        cards.append(_card(intest, corpo))
    if not data.sottomissioni:
        cards.append('<p class="nota">%s</p>'
                     % t_html(lingua, "html.b.nessun_caso"))
    return _stato_sezione(esiti, lingua, non_eseguita=not data.sottomissioni), \
        "\n".join(cards)


def _nota_menzione(vista, lingua):
    if vista.errori:
        stati = ", ".join(str(e.status) for _s, e in vista.errori)
        return t_html(lingua, "html.c.nota_errore", status=stati)
    if not vista.ok_ricerca:
        return t_html(lingua, "html.c.nota_fallita")
    if not vista.esterni_count:
        return t_html(lingua, "html.c.nota_nessun_esterno")
    testo = t_html(lingua, "html.c.nota_mostrati", n=len(vista.voci))
    if vista.altri:
        testo += t_html(lingua, "html.c.nota_altri", n=vista.altri)
    return testo


def _sez_c(data, lingua):
    """C) Menzioni: tabella termine/risultati/esterni/nota."""
    esiti = []
    righe = []
    for vista in data.menzioni:
        for _suffisso, esito in vista.errori:
            esiti.append(esito)
        if vista.ok_ricerca:
            risultati = _esc(vista.totale)
            esterni = _esc(vista.esterni_count)
        else:
            risultati = '<span class="errore-riga">%s</span>' % _nd(lingua)
            esterni = '<span class="errore-riga">%s</span>' % _nd(lingua)
        righe.append([(_esc(vista.termine), "nome mono"), (risultati, "num"),
                      (esterni, "num"), (_nota_menzione(vista, lingua), "dim")])
    if data.menzioni:
        corpo = _tabella([(t_html(lingua, "html.c.tabella.termine"), None),
                          (t_html(lingua, "html.c.tabella.risultati"), "num"),
                          (t_html(lingua, "html.c.tabella.esterni"), "num"),
                          (t_html(lingua, "html.c.tabella.nota"), None)], righe)
    else:
        corpo = '<p class="nota">%s</p>' % t_html(lingua, "html.c.nessuna_ricerca")
    return _stato_sezione(esiti, lingua, non_eseguita=not data.menzioni), corpo


def _sez_d(data, lingua):
    """D) CI/Actions: tabella run + job fallito e primo errore del log in piccolo."""
    esiti = []
    righe = []
    note = []
    for rc in data.ci or []:
        flusso = list(rc.workflows or [])
        if not flusso:
            righe.append([(_esc(rc.nome), "nome"), ("—", None), ("—", None),
                          (_badge("b-neutro",
                                  t_html(lingua, "html.d.nessun_workflow")), None),
                          ("—", None)])
            continue
        vista0 = flusso[0].vista
        if not vista0.esito.ok and vista0.nome is None:
            esiti.append(vista0.esito)
            if vista0.esito.status == 404:
                etichetta = _badge("b-neutro",
                                   t_html(lingua, "html.d.nessuna_actions"))
            else:
                etichetta = _badge("b-err", t_html(
                    lingua, "html.d.errore_http", status=vista0.esito.status))
            righe.append([(_esc(rc.nome), "nome"), ("—", None), ("—", None),
                          (etichetta, None), ("—", None)])
            continue
        for wc in flusso:
            wv = wc.vista
            esiti.append(wv.esito)
            runs = list(wc.runs or [])
            if not runs:
                righe.append([(_esc(rc.nome), "nome"),
                              (_testo(wv.nome, lingua), "mono"),
                              ("—", None), (_badge("b-neutro",
                                                   t_html(lingua, "html.d.nessun_run")),
                                            None),
                              ("—", None)])
                continue
            if not runs[0].vista.esito.ok:
                esiti.append(runs[0].vista.esito)
                righe.append([(_esc(rc.nome), "nome"),
                              (_testo(wv.nome, lingua), "mono"), ("—", None),
                              (_badge("b-err", t_html(
                                  lingua, "html.d.run_non_leggibili",
                                  status=runs[0].vista.esito.status)), None),
                              ("—", None)])
                continue
            for runc in runs:
                rv = runc.vista
                esiti.append(rv.esito)
                if rv.conclusione == "success":
                    chiave = "ok"
                    testo_esito = t_html(lingua, "html.d.successo")
                elif rv.conclusione == "failure":
                    chiave = "err"
                    testo_esito = t_html(lingua, "html.d.fallito")
                else:
                    chiave = "neutro"
                    testo_esito = _esc(_o_nd(rv.conclusione, lingua))
                numero = "#%s" % (rv.numero if rv.numero is not None else "-")
                if rv.nome:
                    numero += " " + _taglia(rv.nome, 40)
                righe.append([
                    (_esc(rc.nome), "nome"),
                    (_testo(wv.nome, lingua), "mono"),
                    (_testo(numero, lingua), "mono"),
                    (_badge("b-" + chiave, testo_esito), None),
                    (_testo(fmt_date(rv.creato), lingua), "mono dim"),
                ])
                if rv.conclusione != "failure":
                    continue
                jobs = list(runc.jobs or [])
                if not jobs:
                    note.append(t_html(lingua, "html.d.nessun_job",
                                       nome=rc.nome, num=rv.numero))
                    continue
                if not jobs[0].vista.esito.ok:
                    note.append(t_html(
                        lingua, "html.d.jobs_non_leggibili", nome=rc.nome,
                        num=rv.numero, status=jobs[0].vista.esito.status,
                        msg=jobs[0].vista.esito.messaggio or ""))
                    continue
                for jc in jobs[:2]:
                    jv = jc.vista
                    testo = t_html(lingua, "html.d.job_fallito",
                                   nome=_o_nd(jv.nome, lingua),
                                   step=_o_nd(jv.step, lingua))
                    if jc.log is None:
                        testo += t_html(lingua, "html.d.log_limite",
                                        n=config.MAX_LOG)
                    elif jc.log.ok:
                        testo += t_html(lingua, "html.d.primo_errore",
                                        errore=_taglia(primo_errore(jc.log.data), 200))
                    else:
                        testo += t_html(lingua, "html.d.log_non_disponibile",
                                        status=jc.log.status,
                                        msg=jc.log.messaggio or "")
                    note.append(testo)
    if data.ci:
        corpo = _tabella([(t_html(lingua, "html.d.tabella.repo"), None),
                          (t_html(lingua, "html.d.tabella.workflow"), None),
                          (t_html(lingua, "html.d.tabella.run"), None),
                          (t_html(lingua, "html.d.tabella.esito"), None),
                          (t_html(lingua, "html.d.tabella.data"), None)], righe)
        for nota in note:
            corpo += '\n<p class="nota">%s</p>' % nota
    else:
        corpo = ('<p class="nota">%s</p>'
                 % t_html(lingua, "html.d.nessun_workflow_raccolta"))
    return _stato_sezione(esiti, lingua, non_eseguita=not data.ci,
                          solo_404_neutro=True), corpo


def _sez_e(data, lingua):
    """E) Notifiche: card errore tradotta o elenco notifiche."""
    v = data.notifiche
    esito = _esito_notifiche(data)
    if v is None and esito is None:
        return (("neutro", t_html(lingua, "html.stato.non_raccolta")),
                '<p class="nota">%s</p>' % t_html(lingua, "html.comune.non_eseguita"))
    if esito == "assente":
        corpo = _card(
            t_html(lingua, "html.e.token_titolo"),
            t_html(lingua, "html.e.token_corpo") + "\n"
            + t_html(lingua, "html.e.token_istruzioni"), "ambra")
        return ("mid", t_html(lingua, "html.stato.token_assente")), corpo
    if esito == "risposta inattesa":
        corpo = _card(t_html(lingua, "html.e.inattesa_titolo"),
                      t_html(lingua, "html.e.inattesa_corpo"), "ambra")
        return ("mid", t_html(lingua, "html.stato.risposta_inattesa")), corpo
    if esito != "OK":
        st = v.esito.status if v is not None and v.esito is not None else -1
        msg = v.esito.messaggio if v is not None and v.esito is not None else ""
        if st in (401, 403):
            corpo = _card(
                t_html(lingua, "html.e.permesso_titolo", status=st),
                t_html(lingua, "html.e.permesso_corpo") + "\n"
                + t_html(lingua, "html.e.permesso_istruzioni"), "rosso")
            return ("err", t_html(lingua, "html.stato.errore_n", n=st)), corpo
        corpo = _card(t_html(lingua, "html.e.errore_titolo", status=st, msg=msg),
                      t_html(lingua, "html.e.errore_corpo"), "rosso")
        return ("err", t_html(lingua, "html.stato.errore_http", status=st)), corpo
    if v.totale == 0:
        corpo = ('<p class="nota">%s</p>'
                 % t_html(lingua, "html.e.accesso_ok_nessuna"))
    else:
        lis = []
        for stato, tipo, titolo, repo, aggiornata in v.voci:
            lis.append('<li><span class="mono">%s</span> [%s] %s | %s | %s</li>'
                       % (_esc(stato), _testo(tipo, lingua), _esc(titolo), _esc(repo),
                          _esc(fmt_date(aggiornata))))
        corpo = ('<ul class="lista">%s</ul>\n<p class="nota">%s</p>'
                 % ("".join(lis), t_html(lingua, "html.e.non_lette",
                                         n=v.non_lette, totale=v.totale)))
    if v.non_lette:
        return ("mid", t_html(lingua, "html.stato.non_lette", n=v.non_lette)), corpo
    return ("ok", t_html(lingua, "html.stato.ok")), corpo


def _sez_f(data, lingua):
    """F) Sintesi: griglia KPI + lo stesso riquadro azioni della testa."""
    st = data.statistiche
    esito_notif = _esito_notifiche(data)
    oa = data.openalex
    citazioni = oa.citazioni_totali if oa is not None else None
    if st is None:
        voci = [
            (None, t_html(lingua, "html.kpi.stelle_totali"), "mid"),
            (None, t_html(lingua, "html.kpi.fork"), "mid"),
            (None, t_html(lingua, "html.kpi.download_release"), "mid"),
            (None, t_html(lingua, "html.kpi.issue_pr"), "mid"),
            (None, t_html(lingua, "html.kpi.notifiche_lab"), "mid"),
            (citazioni, t_html(lingua, "html.kpi.citazioni"),
             "ok" if citazioni is not None else "mid"),
        ]
    else:
        voci = [
            (st.get("stelle", 0), t_html(lingua, "html.kpi.stelle_totali"), "ok"),
            (st.get("fork", 0), t_html(lingua, "html.kpi.fork"), "ok"),
            (st.get("download", 0), t_html(lingua, "html.kpi.download_release"), "ok"),
            (st.get("issue_aperte", 0),
             t_html(lingua, "html.kpi.issue_pr_n", n=st.get("pr_aperte", 0)), "mid"),
            (st.get("notifiche_totali", 0),
             t_html(lingua, "html.kpi.notifiche_n", n=st.get("notifiche_unread", 0)),
             "ok" if esito_notif == "OK" else "mid"),
            (citazioni, t_html(lingua, "html.kpi.citazioni"),
             "ok" if citazioni is not None else "mid"),
        ]
    azioni = list(data.azioni or [])
    if any(("HTTP 403" in a or "HTTP 401" in a or "falliti" in a) for a in azioni):
        stato = ("err", t_html(lingua, "html.stato.azioni_n", n=len(azioni)))
    elif azioni:
        stato = ("mid", t_html(lingua, "html.stato.azioni_n", n=len(azioni)))
    else:
        stato = ("ok", t_html(lingua, "html.stato.nessuna_azione"))
    corpo = _griglia_kpi(voci, lingua) + "\n" + _riquadro_azioni(azioni, lingua)
    return stato, corpo


def _sez_g(data, lingua):
    """G) Zenodo: tabella record + riga totale."""
    zen = data.zenodo
    if zen is None:
        return (("neutro", t_html(lingua, "html.stato.non_raccolta")),
                '<p class="nota">%s</p>' % t_html(lingua, "html.comune.non_eseguita"))
    esiti = []
    righe = []
    for vista, (rid, nome) in zip(zen.viste or [], config.ZENODO_RECORDS):
        esiti.append(vista.esito)
        if vista.esito.ok:
            pubblicato = _testo(vista.pubblicazione, lingua)
            views = _testo(vista.views, lingua)
            download = _testo(vista.download, lingua)
        else:
            pubblicato = views = download = ('<span class="errore-riga">%s</span>'
                                             % _nd(lingua))
        righe.append([(_esc(nome), "nome"), ("10.5281/zenodo." + _esc(rid), "mono"),
                      (pubblicato, "mono dim"), (views, "num"), (download, "num")])
    corpo = _tabella([(t_html(lingua, "html.g.tabella.record"), None),
                      (t_html(lingua, "html.g.tabella.doi"), None),
                      (t_html(lingua, "html.g.tabella.pubblicato"), None),
                      (t_html(lingua, "html.g.tabella.views"), "num"),
                      (t_html(lingua, "html.g.tabella.download"), "num")], righe)
    corpo += ('\n<div class="totale">%s</div>' % t_html(
        lingua, "html.g.totale", download=zen.tot_download, views=zen.tot_views,
        uniche=zen.tot_uniche))
    return _stato_sezione(esiti, lingua), corpo


def _riga_pypi(nome, vista, lingua):
    """Riga PyPI: 429 ambra con «riprovare più tardi», altri errori rossi."""
    if vista.esito.status == 429:
        if vista.retry_avvenuto:
            testo = t_html(lingua, "html.h.pypi_429_retry", nome=nome,
                           secondi=config.RETRY_PYPI_SEC)
        else:
            testo = t_html(lingua, "html.h.pypi_429", nome=nome)
        return '<p class="rate-riga" style="margin:8px 0 0">%s</p>' % testo
    return ('<p class="errore-riga" style="margin:8px 0 0">%s</p>'
            % t_html(lingua, "html.h.pypi_errore", nome=nome,
                     status=vista.esito.status,
                     msg=vista.esito.messaggio or ""))


def _sez_h(data, lingua):
    """H) PyPI: card recenti/complessivo/versione; 429 -> badge ambra con retry."""
    if data.pypi == []:
        nota = t_html(lingua, "html.h.non_configurato")
        return (("neutro", nota),
                _card(t_html(lingua, "html.h.titolo_card",
                             pacchetto=config.PYPI_PACKAGE or "—"),
                      '<p class="nota">%s</p>' % nota, None))
    rec, compl, meta = data.pypi_recenti, data.pypi_complessivo, data.pypi_meta
    if rec is None and compl is None and meta is None:
        return (("neutro", t_html(lingua, "html.stato.non_raccolta")),
                '<p class="nota">%s</p>' % t_html(lingua, "html.comune.non_eseguita"))
    esiti = [x.esito for x in (rec, compl, meta) if x is not None]
    chiave, etichetta = _stato_sezione(esiti, lingua)
    if chiave == "mid" and any(e.status == 429 for e in esiti):
        etichetta = t_html(lingua, "html.stato.rate_limit_429")
    parti = []
    if rec is None:
        parti.append('<p class="nota">%s</p>'
                     % t_html(lingua, "html.h.recenti_non_raccolti"))
    elif rec.esito.ok and isinstance(rec.esito.data, dict):
        parti.append('<p style="margin:0">%s</p>' % t_html(
            lingua, "html.h.recenti", giorno=_o_nd(rec.last_day, lingua),
            settimana=_o_nd(rec.last_week, lingua), mese=_o_nd(rec.last_month, lingua)))
    else:
        parti.append(_riga_pypi(t_html(lingua, "html.h.nome_recenti"), rec, lingua))
    if compl is None:
        parti.append('<p class="nota">%s</p>'
                     % t_html(lingua, "html.h.complessivo_non_raccolto"))
    elif compl.esito.ok and isinstance(compl.esito.data, dict):
        if compl.date_min and compl.date_max:
            intervallo = t_html(lingua, "html.h.intervallo", min=compl.date_min,
                                max=compl.date_max)
        else:
            intervallo = t_html(lingua, "html.h.intervallo_ignoto")
        parti.append('<p style="margin:8px 0 0"><b>%s</b> %s</p>' % (
            t_html(lingua, "html.h.complessivo_etichetta"),
            t_html(lingua, "html.h.complessivo_valore", totale=compl.totale,
                   intervallo=intervallo)))
    else:
        parti.append(_riga_pypi(t_html(lingua, "html.h.nome_complessivo"), compl,
                                lingua))
    if meta is None:
        parti.append('<p class="nota">%s</p>'
                     % t_html(lingua, "html.h.meta_non_raccolta"))
    elif meta.esito.ok and isinstance(meta.esito.data, dict):
        parti.append('<p style="margin:8px 0 0"><b>%s</b> %s</p>' % (
            t_html(lingua, "html.h.meta_etichetta"),
            t_html(lingua, "html.h.meta_valore",
                   versione=_o_nd(meta.versione, lingua),
                   python=_o_nd(meta.requires_python, lingua),
                   upload=data_solo(meta.upload))))
    else:
        parti.append('<p class="errore-riga" style="margin:8px 0 0">%s</p>'
                     % t_html(lingua, "html.h.meta_errore", status=meta.esito.status,
                              msg=meta.esito.messaggio or ""))
    if any(e.status == 429 for e in esiti):
        bordo = "ambra"
    elif any(not e.ok and e.status != 429 for e in esiti):
        bordo = "rosso"
    else:
        bordo = None
    corpo = _card(t_html(lingua, "html.h.titolo_card",
                         pacchetto=config.PYPI_PACKAGE),
                  "\n".join(parti), bordo)
    return (chiave, etichetta), corpo


def _sez_i(data, lingua):
    """I) Citazioni: tabella DOI/citazioni + nota autore; non indicizzato = neutro."""
    oa = data.openalex
    if oa is None:
        return (("neutro", t_html(lingua, "html.stato.non_raccolta")),
                '<p class="nota">%s</p>' % t_html(lingua, "html.comune.non_eseguita"))
    esiti = []
    if oa.autore is not None and oa.autore.esito is not None:
        esiti.append(oa.autore.esito)
    righe = []
    tutti_none = True
    for doi, nome, lav in oa.voci or []:
        if lav is None:
            righe.append([(_esc(doi), "mono dim"), (_esc(nome), None), ("—", "num"),
                          (_badge("b-neutro",
                                  t_html(lingua, "html.stato.non_indicizzato")),
                           "num")])
            continue
        tutti_none = False
        esiti.append(lav.esito)
        if lav.trovato:
            titolo = _esc(_taglia(lav.titolo, 90)) or _esc(nome)
            righe.append([(_esc(doi), "mono dim"), (titolo, None),
                          (_testo(lav.anno, lingua), "num"),
                          (_testo(lav.citazioni, lingua), "num")])
        else:
            righe.append([(_esc(doi), "mono dim"), (_esc(nome), None), ("—", "num"),
                          (_badge("b-err", t_html(
                              lingua, "html.i.errore_http", status=lav.esito.status)),
                           "num")])
    corpo = ""
    if oa.voci:
        corpo += _tabella([(t_html(lingua, "html.i.tabella.doi"), None),
                           (t_html(lingua, "html.i.tabella.lavoro"), None),
                           (t_html(lingua, "html.i.tabella.anno"), "num"),
                           (t_html(lingua, "html.i.tabella.citazioni"), "num")], righe)
    if oa.autore is None:
        nota = t_html(lingua, "html.i.autore_non_disponibile")
    elif oa.autore.esito.ok and oa.autore.trovato:
        nota = t_html(lingua, "html.i.autore", orcid=config.ORCID,
                      nome=_o_nd(oa.autore.nome, lingua),
                      lavori=_o_nd(oa.autore.lavori, lingua),
                      citazioni=_o_nd(oa.autore.citazioni, lingua))
    elif oa.autore.esito.ok:
        nota = t_html(lingua, "html.i.autore_non_trovato", orcid=config.ORCID)
    else:
        nota = t_html(lingua, "html.i.autore_errore",
                      status=oa.autore.esito.status,
                      msg=oa.autore.esito.messaggio or "")
    corpo += '\n<p class="nota">%s</p>' % nota
    corpo += ('\n<div class="totale">%s</div>' % t_html(
        lingua, "html.i.totale",
        trovati=oa.trovati if oa.trovati is not None else "",
        totali=len(config.ZENODO_RECORDS),
        citazioni=oa.citazioni_totali if oa.citazioni_totali is not None else ""))
    chiave, etichetta = _stato_sezione(esiti, lingua, solo_404_neutro=True)
    if chiave == "ok" and oa.voci and tutti_none:
        chiave, etichetta = "neutro", t_html(lingua, "html.stato.non_indicizzato")
    return (chiave, etichetta), corpo


def _cella_bus_factor(vista, lingua):
    esito = vista.esito
    bf = vista.bus_factor
    if esito is not None and not esito.ok:
        return t_html(lingua, "html.j.bus_errore", status=esito.status)
    if bf.n:
        parziale = (t_html(lingua, "html.j.bus_parziale")
                    if bf.parziale else "")
        plurale = "s" if lingua == "en" and bf.n != 1 else ""
        return t_html(lingua, "html.j.bus", n=bf.n, plurale=plurale,
                      parziale=parziale, top=_o_nd(bf.top_login, lingua),
                      quota=bf.top_quota)
    return t_html(lingua, "html.j.bus_nd")


def _cella_frequenza(vista, lingua):
    fq = vista.frequenza
    if fq.n >= 2:
        return t_html(lingua, "html.j.frequenza", n=fq.n,
                      media=fq.media_sec / 86400.0)
    return t_html(lingua, "html.j.frequenza_nd", n=fq.n)


def _cella_issue(vista, lingua):
    ei = vista.esito_issue
    if ei is None or not (ei.ok and isinstance(ei.data, list)):
        stato = ei.status if ei is not None else -1
        return t_html(lingua, "html.j.issue_errore", status=stato)
    if not vista.totali:
        return t_html(lingua, "html.j.issue_nd")
    parziale = (t_html(lingua, "html.j.bus_parziale")
                if vista.parziale else "")
    parti = [t_html(lingua, "html.j.issue", totali=vista.totali,
                    chiuse=vista.chiuse, ratio=vista.closure_ratio or 0.0,
                    parziale=parziale)]
    if vista.tempo_mediano_sec is not None:
        parti.append(t_html(lingua, "html.j.tempo",
                            tempo=fmt_durata(vista.tempo_mediano_sec, lingua),
                            campione=vista.campione))
    else:
        parti.append(t_html(lingua, "html.j.tempo_nd", campione=vista.campione))
    parti.append(t_html(lingua, "html.j.senza", senza=vista.senza_risposta,
                        campione=vista.campione))
    if vista.prima_num is not None:
        parti.append(t_html(lingua, "html.j.prima",
                            num=_o_nd(vista.prima_num, lingua),
                            data=data_solo(vista.prima_data),
                            titolo=_o_nd(_taglia(vista.prima_titolo, 70), lingua)))
    return "<br>".join(parti)


def _sez_j(data, lingua):
    """J) CHAOSS-lite: tabella repo/bus factor/release/issue."""
    if data.chaoss is None:
        return (("neutro", t_html(lingua, "html.stato.non_raccolta")),
                '<p class="nota">%s</p>' % t_html(lingua, "html.comune.non_eseguita"))
    esiti = []
    parziale = False
    righe = []
    for nome, vista in data.chaoss:
        if vista.esito is not None:
            esiti.append(vista.esito)
        if vista.esito_issue is not None:
            esiti.append(vista.esito_issue)
        parziale = parziale or bool(vista.parziale) or bool(vista.bus_factor.parziale)
        righe.append([(_esc(nome), "nome"), (_cella_bus_factor(vista, lingua), None),
                      (_cella_frequenza(vista, lingua), "dim"),
                      (_cella_issue(vista, lingua), "dim")])
    corpo = _tabella([(t_html(lingua, "html.j.tabella.repo"), None),
                      (t_html(lingua, "html.j.tabella.bus_factor"), None),
                      (t_html(lingua, "html.j.tabella.frequenza"), None),
                      (t_html(lingua, "html.j.tabella.issue"), None)], righe)
    corpo += ('\n<p class="nota">%s</p>' % t_html(lingua, "html.j.nota"))
    return _stato_sezione(esiti, lingua, non_eseguita=not data.chaoss,
                          parziale=parziale), corpo


def _voce_hn(vista, lingua):
    """Una voce di ricerca Hacker News (etichetta, hit, eventuale top)."""
    if not vista.esito.ok:
        return ('<li><span class="mono">%s</span>: %s</li>'
                % (_esc(vista.etichetta),
                   t_html(lingua, "html.k.voce_errore", status=vista.esito.status)))
    if vista.nb_hits is None:
        return ('<li><span class="mono">%s</span>: %s</li>'
                % (_esc(vista.etichetta), t_html(lingua, "html.k.voce_inattesa")))
    voci = list(vista.voci or [])
    if not voci:
        return ('<li><span class="mono">%s</span>: %s</li>'
                % (_esc(vista.etichetta), t_html(lingua, "html.k.voce_hit",
                                                 n=vista.rilevanti)))
    prima = voci[0]
    return ('<li><span class="mono">%s</span>: %s</li>'
            % (_esc(vista.etichetta), t_html(
                lingua, "html.k.voce_top", n=vista.rilevanti,
                titolo=_o_nd(_taglia(prima.titolo, 90), lingua),
                data=data_solo(prima.created_at),
                punti=_o_nd(prima.punti, lingua),
                commenti=_o_nd(prima.commenti, lingua))))


def _sez_k(data, lingua):
    """K) Menzioni esterne: tre card (Hacker News, Ecosyste.ms, Internet Archive)."""
    esiti = []
    cards = []

    hn = data.hn
    if hn is None:
        cards.append(_card(
            t_html(lingua, "html.k.hn_titolo")
            + ' <span class="mono dim">' + t_html(lingua, "html.k.hn_url") + '</span>',
            '<p class="nota">%s</p>' % t_html(lingua, "html.k.non_raccolto")))
    else:
        viste = list(hn.viste or [])
        url_vista = hn.url_vista
        n_ricerche = len(viste) + (1 if url_vista is not None else 0)
        corpo = ('<p style="margin:0">%s</p>' % t_html(
            lingua, "html.k.hn_riepilogo", n=n_ricerche, termini=len(viste),
            rilevanti=_o_nd(hn.dedup_totali, lingua)))
        lis = []
        for vista in viste:
            esiti.append(vista.esito)
            lis.append(_voce_hn(vista, lingua))
        if url_vista is not None:
            esiti.append(url_vista.esito)
            lis.append(_voce_hn(url_vista, lingua))
        if lis:
            corpo += '<ul class="lista">%s</ul>' % "".join(lis)
        if not hn.dedup_totali:
            corpo += ('<p class="nota">%s</p>'
                      % t_html(lingua, "html.k.hn_nessuna"))
        cards.append(_card(
            t_html(lingua, "html.k.hn_titolo")
            + ' <span class="mono dim">' + t_html(lingua, "html.k.hn_url") + '</span>',
            corpo))

    eco = data.ecosystems
    if eco is None:
        cards.append(_card(
            t_html(lingua, "html.k.eco_titolo")
            + ' <span class="mono dim">' + t_html(lingua, "html.k.eco_url") + '</span>',
            '<p class="nota">%s</p>' % t_html(lingua, "html.k.non_raccolto")))
    else:
        lis = []
        for nome, vista in eco.repos or []:
            if vista is None:
                esiti.append(None)
                lis.append('<li><span class="mono">%s</span>: %s</li>'
                           % (_esc(nome), t_html(lingua,
                                                 "html.k.eco_errore_vista")))
                continue
            esiti.append(vista.esito)
            if not vista.esito.ok:
                if vista.esito.status == 404:
                    lis.append('<li><span class="mono">%s</span>: %s%s</li>'
                               % (_esc(nome),
                                  t_html(lingua, "html.k.eco_non_indicizzato"),
                                  t_html(lingua, "html.k.eco_informativo")))
                else:
                    lis.append('<li><span class="mono">%s</span>: %s</li>'
                               % (_esc(nome), t_html(
                                   lingua, "html.k.eco_errore",
                                   status=vista.esito.status,
                                   msg=vista.esito.messaggio or "")))
                continue
            lis.append('<li><span class="mono">%s</span>: %s</li>'
                       % (_esc(nome), t_html(
                           lingua, "html.k.eco_repo",
                           stelle=_o_nd(vista.stelle, lingua),
                           fork=_o_nd(vista.fork, lingua),
                           issue=_o_nd(vista.issue_aperte, lingua),
                           licenza=_o_nd(vista.licenza, lingua),
                           data=_o_nd(data_solo(vista.sincronizzato), lingua))))
        p = eco.pacchetto
        if p is not None:
            esiti.append(p.esito)
            nome_pkg = _o_nd(p.nome or config.PYPI_PACKAGE, lingua)
            if p.esito.ok:
                versione = (("v" + p.ultima_versione) if p.ultima_versione
                            else _nd(lingua))
                lis.append('<li>%s</li>' % t_html(
                    lingua, "html.k.pacchetto", nome=nome_pkg,
                    registro=config.ECOSYSTEMS_REGISTRY, versione=versione,
                    data=_o_nd(data_solo(p.ultima_data), lingua),
                    versioni=_o_nd(p.versioni, lingua),
                    pacchetti=_o_nd(p.dipendenti_pacchetti, lingua),
                    repo=_o_nd(p.dipendenti_repo, lingua)))
            elif p.esito.status == 404:
                lis.append('<li>%s</li>' % t_html(
                    lingua, "html.k.pacchetto_404", nome=nome_pkg,
                    registro=config.ECOSYSTEMS_REGISTRY))
            else:
                lis.append('<li>%s</li>' % t_html(
                    lingua, "html.k.pacchetto_errore", nome=nome_pkg,
                    registro=config.ECOSYSTEMS_REGISTRY, status=p.esito.status,
                    msg=p.esito.messaggio or ""))
        corpo = (('<ul class="lista">%s</ul>' % "".join(lis)) if lis else
                 '<p class="nota">%s</p>' % t_html(lingua, "html.k.nessun_repo"))
        cards.append(_card(
            t_html(lingua, "html.k.eco_titolo")
            + ' <span class="mono dim">' + t_html(lingua, "html.k.eco_url") + '</span>',
            corpo))

    arch = data.archive
    if arch is None:
        cards.append(_card(
            t_html(lingua, "html.k.ia_titolo")
            + ' <span class="mono dim">' + t_html(lingua, "html.k.ia_url") + '</span>',
            '<p class="nota">%s</p>' % t_html(lingua, "html.k.non_raccolto")))
    else:
        lis = []
        for vista in arch.viste or []:
            esiti.append(vista.esito)
            if not vista.esito.ok:
                lis.append('<li><span class="mono">%s</span>: %s</li>'
                           % (_esc(vista.etichetta), t_html(
                               lingua, "html.k.ia_errore", status=vista.esito.status)))
                continue
            if vista.num_found is None:
                lis.append('<li><span class="mono">%s</span>: %s</li>'
                           % (_esc(vista.etichetta),
                              t_html(lingua, "html.k.ia_inattesa")))
                continue
            items = list(vista.items or [])
            if not items:
                lis.append('<li><span class="mono">%s</span>: %s</li>'
                           % (_esc(vista.etichetta), t_html(
                               lingua, "html.k.ia_item", n=vista.num_found)))
                continue
            prima = items[0]
            lis.append('<li><span class="mono">%s</span>: %s</li>'
                       % (_esc(vista.etichetta), t_html(
                           lingua, "html.k.ia_top", n=vista.num_found,
                           titolo=_o_nd(_taglia(prima.titolo, 90), lingua),
                           data=_o_nd(data_solo(prima.data), lingua))))
        corpo = (('<ul class="lista">%s</ul>' % "".join(lis)) if lis else
                 '<p class="nota">%s</p>' % t_html(lingua, "html.k.nessuna_query"))
        corpo += ('<p class="nota">%s</p>' % t_html(lingua, "html.k.ia_nota"))
        cards.append(_card(
            t_html(lingua, "html.k.ia_titolo")
            + ' <span class="mono dim">' + t_html(lingua, "html.k.ia_url") + '</span>',
            corpo))

    non_eseguita = hn is None and eco is None and arch is None
    return _stato_sezione(esiti, lingua, non_eseguita=non_eseguita,
                          solo_404_neutro=True), "\n".join(cards)


# ---------------------------------------------------------------- composizione

_SEZIONI = [
    ("A", "a", "html.sezione.a.indice"),
    ("B", "b", "html.sezione.b.indice"),
    ("C", "c", "html.sezione.c.indice"),
    ("D", "d", "html.sezione.d.indice"),
    ("E", "e", "html.sezione.e.indice"),
    ("F", "f", "html.sezione.f.indice"),
    ("G", "g", "html.sezione.g.indice"),
    ("H", "h", "html.sezione.h.indice"),
    ("I", "i", "html.sezione.i.indice"),
    ("J", "j", "html.sezione.j.indice"),
    ("K", "k", "html.sezione.k.indice"),
]

_CHIAVI_TITOLO = {
    "a": "html.sezione.a.titolo",
    "b": "html.sezione.b.titolo",
    "c": "html.sezione.c.titolo",
    "d": "html.sezione.d.titolo",
    "e": "html.sezione.e.titolo",
    "f": "html.sezione.f.titolo",
    "g": "html.sezione.g.titolo",
    "h": "html.sezione.h.titolo",
    "i": "html.sezione.i.titolo",
    "j": "html.sezione.j.titolo",
    "k": "html.sezione.k.titolo",
}

_FUNZIONI_SEZIONE = {
    "a": _sez_a, "b": _sez_b, "c": _sez_c, "d": _sez_d, "e": _sez_e, "f": _sez_f,
    "g": _sez_g, "h": _sez_h, "i": _sez_i, "j": _sez_j, "k": _sez_k,
}


def _titolo_sezione(identificatore, data, lingua):
    if identificatore == "a":
        return t_html(lingua, _CHIAVI_TITOLO["a"], n=len(data.repos))
    if identificatore == "h":
        return t_html(lingua, _CHIAVI_TITOLO["h"], pacchetto=config.PYPI_PACKAGE)
    return t_html(lingua, _CHIAVI_TITOLO[identificatore])


def _sezione(lettera, identificatore, titolo, stato, corpo):
    chiave, etichetta = stato
    return ('<section class="sez" id="%s">\n<header>\n'
            '<span class="lettera">%s</span>\n<h2>%s</h2>\n'
            '<span class="stato">%s</span>\n</header>\n%s\n</section>'
            % (identificatore, _esc(lettera), titolo,
               _badge("b-" + chiave, etichetta), corpo))


def _indice(sezioni, lingua):
    voci = []
    for lettera, identificatore, _titolo, titolo_indice, chiave, _etichetta, _corpo in sezioni:
        voci.append('<li><a href="#%s">%s%s</a></li>'
                    % (identificatore, _pallino(chiave),
                       lettera + " · " + titolo_indice))
    return ('<nav class="indice">\n<h2>%s</h2>\n<ul>\n%s\n</ul>\n'
            '</nav>' % (t_html(lingua, "html.indice.titolo"), "\n".join(voci)))


def _footer(data, path, lingua):
    cont = data.contatori
    if cont is not None:
        remaining = cont.rate_remaining
        limit = cont.rate_limit
        chiamate = cont.chiamate
    else:
        remaining = limit = chiamate = _nd(lingua)
    righe = ['<div class="riga">%s</div>' % t_html(
        lingua, "html.footer.rate", remaining=remaining, limit=limit,
        chiamate=chiamate)]
    if path:
        testo_path = str(path)
        if testo_path.lower().endswith(".html"):
            righe.append('<div class="riga">%s</div>' % t_html(
                lingua, "html.footer.copia", percorso=testo_path[:-5] + ".txt"))
    righe.append('<div class="firma">%s</div>' % t_html(
        lingua, "html.footer.firma", versione=_VERSIONE))
    return '<footer>\n%s\n</footer>' % "\n".join(righe)


def _head(titolo):
    return ('<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            '<title>%s</title>\n<style>\n%s\n</style>\n</head>'
            % (_esc(titolo), _CSS))


def costruisci_html(data, path=None, lingua=None):
    """Pagina HTML completa (pura): data -> stessa stringa; path solo per la riga .txt.

    `lingua=None` usa `config.REPORT_LANGUAGE` (default `en`); il codice
    effettivo finisce in `<html lang="...">` e sceglie il catalogo HTML.
    """
    lingua = lingua_valida(config.REPORT_LANGUAGE if lingua is None else lingua)
    calcolate = []
    for lettera, identificatore, chiave_indice in _SEZIONI:
        stato, corpo = _FUNZIONI_SEZIONE[identificatore](data, lingua)
        chiave, etichetta = stato
        calcolate.append((lettera, identificatore,
                          _titolo_sezione(identificatore, data, lingua),
                          t_html(lingua, chiave_indice),
                          chiave, etichetta, corpo))
    indice = _indice(calcolate, lingua)
    corpo_sezioni = "\n".join(
        _sezione(lettera, identificatore, titolo, (chiave, etichetta), corpo)
        for lettera, identificatore, titolo, _ti, chiave, etichetta, corpo in calcolate)
    avvio = (data.avvio.strftime("%Y-%m-%d %H:%M") if data.avvio is not None
             else _nd(lingua))
    return "\n".join([
        "<!doctype html>",
        '<html lang="%s">' % lingua,
        _head(t_html(lingua, "html.head.titolo", data=avvio)),
        "<body>",
        _header(lingua),
        "<main>",
        _hero(data, lingua),
        _riquadro_azioni(data.azioni, lingua),
        _kpi_testa(data, lingua),
        indice,
        corpo_sezioni,
        _footer(data, path, lingua),
        "</main>",
        "</body>",
        "</html>",
        "",
    ])


def render_html(data, path, lingua=None):
    """Scrive la pagina su path (utf-8, newline LF) e ritorna la stringa scritta."""
    testo = costruisci_html(data, path, lingua)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(testo)
    return testo
