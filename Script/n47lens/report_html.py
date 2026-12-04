# -*- coding: utf-8 -*-
"""Report HTML del run (F4-A): pagina unica di sola lettura dalla stessa ReportData.

Zero rete, zero dipendenze (solo stdlib), nessuna stampa: costruisce l'HTML dalla
sola ReportData con CSS inline e badge semantici, con l'aspetto del mockup approvato
Documenti\\mockup\\mockup_report_html.html. Sezioni A-K nell'ordine del report
testuale, indice con pallini di stato, un unico `<details>` nella sezione A. Ogni
valore dinamico passa da html.escape(quote=True) e il troncamento avviene prima
dell'escape. `report.py` resta l'unico autore del report testuale: qui il testo non
cambia di un byte.

API: `costruisci_html(data, path=None) -> str` (pura) e `render_html(data, path)`
(scrive utf-8 con newline LF e ritorna la stringa scritta; unico errore previsto:
OSError).
"""

import html

try:
    from . import __version__ as _VERSIONE
except ImportError:
    _VERSIONE = "F4-A"

from . import config
from .github_api import primo_errore
from .report import data_solo, fmt_date, fmt_durata

_FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
          '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
          '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;600;700'
          '&family=Orbitron:wght@700;900&family=Share+Tech+Mono&display=swap" rel="stylesheet">')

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


def _testo(valore):
    """Escape con fallback «n/d» per i campi assenti."""
    return _esc(valore) or "n/d"


def _taglia(valore, n):
    """Tronca a n caratteri (prima dell'escape, per non spezzare entita' HTML)."""
    testo = "" if valore is None else str(valore)
    return testo[:n] + ("..." if len(testo) > n else "")


def _dato(esito, valore):
    """Cella da un esito: valore escapato se ok, «n/d» neutro senza dato, rosso se errore."""
    if esito is None or not esito.ok:
        return '<span class="errore-riga">n/d</span>'
    if valore is None:
        return "n/d"
    return _esc(valore)


def _badge(classe, testo):
    return '<span class="badge %s">%s</span>' % (classe, _esc(testo))


def _pallino(chiave):
    return '<span class="pallino p-%s"></span>' % chiave


def _stato_sezione(esiti, non_eseguita=False, parziale=False, solo_404_neutro=False):
    """Stato deterministico di sezione: ok/mid/err/neutro + etichetta badge."""
    esiti = [e for e in esiti if e is not None]
    if non_eseguita:
        return "neutro", "non raccolta"
    if any(e.status == 429 for e in esiti):
        return "mid", "rate limit"
    errori = [e for e in esiti if e.status != 200]
    if solo_404_neutro:
        errori = [e for e in errori if e.status != 404]
    if errori:
        return "err", "errore (HTTP %s)" % errori[0].status
    if parziale:
        return "mid", "parziale"
    if any(e.status == 404 for e in esiti):
        return "neutro", "non indicizzato"
    return "ok", "OK"


def _tabella(headers, righe):
    """Tabella HTML: headers = [(testo, classe)], righe = [[(html_gia_escapato, classe)]].

    Ogni cella arriva gia' escapata dai chiamanti; qui si aggiungono solo i tag.
    """
    thead = "".join(
        ('<th class="%s">%s</th>' % (cls, _esc(testo))) if cls else ("<th>%s</th>" % _esc(testo))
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


def _griglia_kpi(voci):
    """Griglia KPI: voci = [(valore, etichetta, classe «ok»/«mid»/None)]."""
    celle = []
    for valore, etichetta, classe in voci:
        cls = "voce" + (" " + classe if classe else "")
        celle.append('<div class="%s"><div class="val">%s</div><div class="lab">%s</div></div>'
                     % (cls, _esc("n/d" if valore is None else valore), _esc(etichetta)))
    return '<div class="kpi">\n%s\n</div>' % "\n".join(celle)


def _esito_notifiche(data):
    if data.esito_notifiche is not None:
        return data.esito_notifiche
    if data.notifiche is not None:
        return data.notifiche.esito_accesso
    return None


# ---------------------------------------------------------------- testata e azioni

def _header():
    return ('<div class="topbar">\n'
            '<div class="brand"><span class="punto">●</span> N47Lens</div>\n'
            '<div class="spazio"></div>\n'
            '<div class="sigillo">report di sola lettura</div>\n'
            '</div>')


def _hero(data):
    avvio = data.avvio.strftime("%Y-%m-%d %H:%M") if data.avvio is not None else "n/d"
    contatori = data.contatori
    chiamate = contatori.chiamate if contatori is not None else "n/d"
    return ('<div class="hero">\n'
            '<h1>Report di monitoraggio pubblicazioni</h1>\n'
            '<p>GitHub · JOSS/pyOpenSci · Zenodo · PyPI · OpenAlex · CHAOSS · Hacker News · '
            'Ecosyste.ms · Internet Archive</p>\n'
            '<div class="meta"><b>Esecuzione:</b> %s (locale) &nbsp;·&nbsp; '
            '<b>Durata:</b> %s &nbsp;·&nbsp; <b>Versione:</b> %s &nbsp;·&nbsp; '
            '<b>Client:</b> %s &nbsp;·&nbsp; <b>Chiamate HTTP:</b> %s</div>\n'
            '</div>' % (_esc(avvio), _esc(fmt_durata(data.durata_sec)),
                        _esc(data.versione) or "n/d", _esc(data.client_usato) or "n/d",
                        _esc(chiamate)))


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


def _riquadro_azioni(azioni):
    """Riquadro «RICHIEDE AZIONE?»: verde se lista vuota, ambra altrimenti, rosso se grave."""
    azioni = list(azioni or [])
    grave = any(("HTTP 403" in a or "HTTP 401" in a or "falliti" in a) for a in azioni)
    if not azioni:
        chiave, titolo = "ok", "Richiede azione? No — nessuna azione richiesta"
    elif grave:
        chiave = "err"
        titolo = "Richiede azione? Sì — %d voci" % len(azioni)
    else:
        chiave = "mid"
        titolo = "Richiede azione? Sì — %d voci" % len(azioni)
    voci = ""
    if azioni:
        lis = []
        for azione in azioni:
            classe, etichetta = _tag_azione(azione)
            lis.append('<li><span class="tag %s">%s</span> %s</li>'
                       % (classe, _esc(etichetta), _esc(azione)))
        voci = "<ul>%s</ul>" % "".join(lis)
    return ('<div class="azione %s">\n<div class="semaforo %s" title="Richiede azione"></div>\n'
            '<div>\n<h2>%s</h2>\n%s\n</div>\n</div>\n'
            '<p class="nota">Le voci sopra sono informative: nessuna modifica viene fatta '
            'automaticamente da questo report.</p>' % (chiave, chiave, _esc(titolo), voci))


def _kpi_testa(data):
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
        (st.get("stelle", 0), "stelle (%d repo)" % len(data.repos),
         "ok" if data.repos else "mid"),
        (st.get("fork", 0), "fork", "ok"),
        (st.get("download", 0), "download release GitHub", "ok"),
        (pypi_dl, "download PyPI complessivi", "ok" if pypi_dl is not None else "mid"),
        (zen_dl, "download Zenodo", "ok" if zen_dl is not None else "mid"),
        (notif, "notifiche GitHub", "ok" if notif is not None else "mid"),
        (rate, "rate limit GitHub", "ok" if rate is not None else "mid"),
    ]
    return _griglia_kpi(voci)


# ---------------------------------------------------------------- sezioni A-K

def _sez_a(data):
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
            (_dato(ana.esito, ana.stelle), "num"),
            (_dato(ana.esito, ana.fork), "num"),
            (_dato(iss.esito, iss.n_issue if iss.esito.ok else None), "num"),
            (_dato(iss.esito, iss.n_pr if iss.esito.ok else None), "num"),
            (_dato(vis.esito, views), "num"),
            (_dato(clo.esito, clones), "num"),
            (_dato(rel.esito, len(rel.voci) if rel.esito.ok else None), "num"),
            (_dato(ana.esito, push), "mono dim"),
        ])
        if rel.esito.ok and rel.voci:
            tags = ["%s (%s)" % (_testo(tag), _esc(data_solo(pubblicata)))
                    for tag, pubblicata, _n, _d in rel.voci[:8]]
            testo_rel = "%d release: %s%s" % (len(rel.voci), ", ".join(tags),
                                              ", ..." if len(rel.voci) > 8 else "")
            testo_rel += " · download: %d" % rel.download_totali
        elif rel.esito.ok:
            testo_rel = "nessuna release"
        else:
            testo_rel = ('<span class="errore-riga">release non leggibili '
                         '(HTTP %s)</span>' % rel.esito.status)
        if com.esito.ok and com.data:
            testo_com = "%s — «%s»" % (_esc(fmt_date(com.data)),
                                       _testo(_taglia(com.messaggio, 70)))
        elif com.esito.ok:
            testo_com = "nessun commit"
        else:
            testo_com = ('<span class="errore-riga">non leggibile '
                         '(HTTP %s)</span>' % com.esito.status)
        dettagli.append('<div class="dim"><b class="mono">%s</b> — %s · ultimo commit: %s</div>'
                        % (_esc(repo.nome), testo_rel, testo_com))
    if data.repos:
        corpo = _tabella([("Repo", None), ("Stelle", "num"), ("Fork", "num"),
                          ("Issue", "num"), ("PR", "num"), ("Views 14gg", "num"),
                          ("Clones 14gg", "num"), ("Release", "num"),
                          ("Ultimo push", None)], righe)
        corpo += ('<p class="nota">Views e Clones sono «totali / unici» negli ultimi 14 '
                  'giorni. Le colonne vuote contano 0, non «dato mancante».</p>')
        corpo += ('\n<details>\n<summary>Dettaglio release e ultimo commit (%d repo)'
                  '</summary>\n%s\n</details>' % (len(data.repos), "\n".join(dettagli)))
    else:
        corpo = '<p class="nota">Nessun repo in raccolta.</p>'
    return _stato_sezione(esiti, non_eseguita=not data.repos, parziale=parziale), corpo


def _stato_sottomissione(vista):
    """Badge del caso JOSS/pyOpenSci: aperta/in attesa ambra, chiusa/rifiutata rossa."""
    if vista.stato == "open":
        return "mid", "aperta · in attesa"
    etichette = [str(label).lower() for label in (vista.label or [])]
    if "rejected" in etichette or "rifiutata" in etichette:
        return "err", "chiusa · rifiutata"
    return "err", "chiusa"


def _sez_b(data):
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
            cards.append(_card(intest,
                               '<p class="errore-riga" style="margin:0">Issue non leggibile '
                               '(HTTP %s)%s</p>' % (v.esito.status, _esc(v.esito.messaggio))))
            continue
        chiave, etichetta = _stato_sottomissione(v)
        intest += " &nbsp;" + _badge("b-" + chiave, etichetta)
        label = ", ".join(v.label) or "nessuna"
        corpo = ('<p class="dim" style="margin:0 0 6px">Titolo: «%s» · Creato %s · '
                 'Aggiornato %s · Commenti: %s · Label: %s</p>'
                 % (_testo(_taglia(v.titolo, 110)), _testo(fmt_date(v.creato)),
                    _testo(fmt_date(v.aggiornato)), _testo(v.commenti), _esc(label)))
        ec = v.esito_commenti
        if ec is not None and ec.ok and isinstance(ec.data, list):
            if v.commenti_letti == 0:
                corpo += '<p class="nota">Commenti: nessuno.</p>'
            else:
                lis = []
                for creata, login, tronco, nuovo in v.ultimi:
                    tag = '<span class="nuovo">NUOVO</span>' if nuovo else ""
                    lis.append('<li><span class="mono">%s</span> — %s: <em>%s</em>%s</li>'
                               % (_esc(fmt_date(creata)), _testo(login), _esc(tronco), tag))
                corpo += '<ul class="lista">%s</ul>' % "".join(lis)
            corpo += ('<p class="nota">Commenti nuovi dopo la soglia (%s): <b>%s</b>.</p>'
                      % (_testo(data_solo(v.soglia_dt)), _esc(v.nuovi)))
        else:
            stato = ec.status if ec is not None else -1
            messaggio = ec.messaggio if ec is not None else ""
            corpo += ('<p class="nota errore-riga">Commenti non leggibili (HTTP %s)%s</p>'
                      % (stato, _esc(messaggio)))
        cards.append(_card(intest, corpo))
    if not data.sottomissioni:
        cards.append('<p class="nota">Nessun caso di sottomissione in raccolta.</p>')
    return _stato_sezione(esiti, non_eseguita=not data.sottomissioni), "\n".join(cards)


def _nota_menzione(vista):
    if vista.errori:
        stati = ", ".join(str(e.status) for _s, e in vista.errori)
        return '<span class="errore-riga">ricerca non riuscita (HTTP %s)</span>' % _esc(stati)
    if not vista.ok_ricerca:
        return "ricerca non riuscita"
    if not vista.esterni_count:
        return "nessun risultato esterno"
    testo = "%d mostrati" % len(vista.voci)
    if vista.altri:
        testo += " · altri %d non mostrati" % vista.altri
    return _esc(testo)


def _sez_c(data):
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
            risultati = '<span class="errore-riga">n/d</span>'
            esterni = '<span class="errore-riga">n/d</span>'
        righe.append([(_esc(vista.termine), "nome mono"), (risultati, "num"),
                      (esterni, "num"), (_nota_menzione(vista), "dim")])
    if data.menzioni:
        corpo = _tabella([("Termine", None), ("Risultati", "num"), ("Esterni", "num"),
                          ("Nota", None)], righe)
    else:
        corpo = '<p class="nota">Nessuna ricerca eseguita.</p>'
    return _stato_sezione(esiti, non_eseguita=not data.menzioni), corpo


def _sez_d(data):
    """D) CI/Actions: tabella run + job fallito e primo errore del log in piccolo."""
    esiti = []
    righe = []
    note = []
    for rc in data.ci or []:
        flusso = list(rc.workflows or [])
        if not flusso:
            righe.append([(_esc(rc.nome), "nome"), ("—", None), ("—", None),
                          (_badge("b-neutro", "nessun workflow"), None), ("—", None)])
            continue
        vista0 = flusso[0].vista
        if not vista0.esito.ok and vista0.nome is None:
            esiti.append(vista0.esito)
            if vista0.esito.status == 404:
                etichetta = _badge("b-neutro", "nessuna Actions (404)")
            else:
                etichetta = _badge("b-err", "errore (HTTP %s)" % vista0.esito.status)
            righe.append([(_esc(rc.nome), "nome"), ("—", None), ("—", None),
                          (etichetta, None), ("—", None)])
            continue
        for wc in flusso:
            wv = wc.vista
            esiti.append(wv.esito)
            runs = list(wc.runs or [])
            if not runs:
                righe.append([(_esc(rc.nome), "nome"), (_testo(wv.nome), "mono"),
                              ("—", None), (_badge("b-neutro", "nessun run"), None),
                              ("—", None)])
                continue
            if not runs[0].vista.esito.ok:
                esiti.append(runs[0].vista.esito)
                righe.append([(_esc(rc.nome), "nome"), (_testo(wv.nome), "mono"),
                              ("—", None),
                              (_badge("b-err", "run non leggibili (HTTP %s)"
                                      % runs[0].vista.esito.status), None),
                              ("—", None)])
                continue
            for runc in runs:
                rv = runc.vista
                esiti.append(rv.esito)
                if rv.conclusione == "success":
                    chiave, testo_esito = "ok", "successo"
                elif rv.conclusione == "failure":
                    chiave, testo_esito = "err", "fallito"
                else:
                    chiave, testo_esito = "neutro", rv.conclusione or "n/d"
                numero = "#%s" % (rv.numero if rv.numero is not None else "-")
                if rv.nome:
                    numero += " " + _taglia(rv.nome, 40)
                righe.append([
                    (_esc(rc.nome), "nome"),
                    (_testo(wv.nome), "mono"),
                    (_testo(numero), "mono"),
                    (_badge("b-" + chiave, testo_esito), None),
                    (_testo(fmt_date(rv.creato)), "mono dim"),
                ])
                if rv.conclusione != "failure":
                    continue
                jobs = list(runc.jobs or [])
                if not jobs:
                    note.append("%s: nessun job marcato failure nei dettagli del run #%s."
                                % (rc.nome, rv.numero))
                    continue
                if not jobs[0].vista.esito.ok:
                    note.append("%s run #%s: jobs non leggibili (HTTP %s)%s"
                                % (rc.nome, rv.numero, jobs[0].vista.esito.status,
                                   jobs[0].vista.esito.messaggio))
                    continue
                for jc in jobs[:2]:
                    jv = jc.vista
                    testo = "Job fallito %s | step: %s" % (_testo(jv.nome), _testo(jv.step))
                    if jc.log is None:
                        testo += " — log non scaricato (limite %d raggiunto)" % config.MAX_LOG
                    elif jc.log.ok:
                        testo += " — primo errore: %s" % _taglia(primo_errore(jc.log.data), 200)
                    else:
                        testo += (" — log non disponibile (HTTP %s)%s"
                                  % (jc.log.status, jc.log.messaggio or ""))
                    note.append(testo)
    if data.ci:
        corpo = _tabella([("Repo", None), ("Workflow", None), ("Run", None),
                          ("Esito", None), ("Data", None)], righe)
        for nota in note:
            corpo += '\n<p class="nota">%s</p>' % _esc(nota)
    else:
        corpo = '<p class="nota">Nessun workflow in raccolta.</p>'
    return _stato_sezione(esiti, non_eseguita=not data.ci, solo_404_neutro=True), corpo


def _sez_e(data):
    """E) Notifiche: card errore tradotta o elenco notifiche."""
    v = data.notifiche
    esito = _esito_notifiche(data)
    if v is None and esito is None:
        return ("neutro", "non raccolta"), '<p class="nota">Raccolta non eseguita.</p>'
    if esito == "assente":
        corpo = _card(
            "Notifiche non eseguibili (token assente)",
            '<p style="margin:0">GH_NOTIF_TOKEN assente nel file '
            '<span class="mono">.env</span>: la sezione non è eseguibile.</p>\n'
            '<p class="nota">Cosa fare: creare <span class="mono">GH_NOTIF_TOKEN</span> con '
            'il permesso «Notifications» e aggiornare il file <span class="mono">.env</span>. '
            'Nessun token viene mai mostrato in questo report.</p>', "ambra")
        return ("mid", "token assente"), corpo
    if esito == "risposta inattesa":
        corpo = _card("Notifiche: risposta inattesa dal server",
                      '<p style="margin:0">Il server ha risposto in un formato non previsto: '
                      'riprovare al prossimo run.</p>', "ambra")
        return ("mid", "risposta inattesa"), corpo
    if esito != "OK":
        st = v.esito.status if v is not None and v.esito is not None else -1
        msg = v.esito.messaggio if v is not None and v.esito is not None else ""
        if st in (401, 403):
            corpo = _card(
                "Notifiche non accessibili (HTTP %d)" % st,
                '<p style="margin:0">Il token esiste ma non ha il permesso '
                '<span class="mono">Notifications</span> (oppure è scaduto).</p>\n'
                '<p class="nota">Cosa fare: rigenerare <span class="mono">GH_NOTIF_TOKEN'
                '</span> con il permesso «Notifications» fra i permessi del token e aggiornare '
                'il file <span class="mono">.env</span>. Nessun token viene mai mostrato in '
                'questo report.</p>', "rosso")
            return ("err", "errore %d" % st), corpo
        corpo = _card("Notifiche: errore (HTTP %s)%s" % (st, _esc(msg)),
                      '<p style="margin:0">Errore non legato ai permessi: riprovare al '
                      'prossimo run.</p>', "rosso")
        return ("err", "errore (HTTP %s)" % st), corpo
    if v.totale == 0:
        corpo = '<p class="nota">Accesso OK (HTTP 200). Nessuna notifica.</p>'
    else:
        lis = []
        for stato, tipo, titolo, repo, aggiornata in v.voci:
            lis.append('<li><span class="mono">%s</span> [%s] %s | %s | %s</li>'
                       % (_esc(stato), _testo(tipo), _esc(titolo), _esc(repo),
                          _esc(fmt_date(aggiornata))))
        corpo = ('<ul class="lista">%s</ul>\n<p class="nota">Non lette: <b>%d</b> / %d.</p>'
                 % ("".join(lis), v.non_lette, v.totale))
    if v.non_lette:
        return ("mid", "%d non lette" % v.non_lette), corpo
    return ("ok", "OK"), corpo


def _sez_f(data):
    """F) Sintesi: griglia KPI + lo stesso riquadro azioni della testa."""
    st = data.statistiche
    esito_notif = _esito_notifiche(data)
    oa = data.openalex
    citazioni = oa.citazioni_totali if oa is not None else None
    if st is None:
        voci = [
            (None, "stelle totali", "mid"),
            (None, "fork", "mid"),
            (None, "download release GitHub", "mid"),
            (None, "issue aperte / PR", "mid"),
            (None, "notifiche", "mid"),
            (citazioni, "citazioni OpenAlex", "ok" if citazioni is not None else "mid"),
        ]
    else:
        voci = [
            (st.get("stelle", 0), "stelle totali", "ok"),
            (st.get("fork", 0), "fork", "ok"),
            (st.get("download", 0), "download release GitHub", "ok"),
            (st.get("issue_aperte", 0), "issue aperte · %d PR" % st.get("pr_aperte", 0),
             "mid"),
            (st.get("notifiche_totali", 0),
             "notifiche · %d non lette" % st.get("notifiche_unread", 0),
             "ok" if esito_notif == "OK" else "mid"),
            (citazioni, "citazioni OpenAlex", "ok" if citazioni is not None else "mid"),
        ]
    azioni = list(data.azioni or [])
    if any(("HTTP 403" in a or "HTTP 401" in a or "falliti" in a) for a in azioni):
        stato = ("err", "%d azioni" % len(azioni))
    elif azioni:
        stato = ("mid", "%d azioni" % len(azioni))
    else:
        stato = ("ok", "nessuna azione")
    corpo = _griglia_kpi(voci) + "\n" + _riquadro_azioni(azioni)
    return stato, corpo


def _sez_g(data):
    """G) Zenodo: tabella record + riga totale."""
    zen = data.zenodo
    if zen is None:
        return ("neutro", "non raccolta"), '<p class="nota">Raccolta non eseguita.</p>'
    esiti = []
    righe = []
    for vista, (rid, nome) in zip(zen.viste or [], config.ZENODO_RECORDS):
        esiti.append(vista.esito)
        if vista.esito.ok:
            pubblicato = _testo(vista.pubblicazione)
            views = _testo(vista.views)
            download = _testo(vista.download)
        else:
            pubblicato = views = download = '<span class="errore-riga">n/d</span>'
        righe.append([(_esc(nome), "nome"), ("10.5281/zenodo." + _esc(rid), "mono"),
                      (pubblicato, "mono dim"), (views, "num"), (download, "num")])
    corpo = _tabella([("Record", None), ("DOI", None), ("Pubblicato", None),
                      ("Views", "num"), ("Download", "num")], righe)
    corpo += ('\n<div class="totale">Totale: %s download · %s views (%s uniche)</div>'
              % (_esc(zen.tot_download), _esc(zen.tot_views), _esc(zen.tot_uniche)))
    return _stato_sezione(esiti), corpo


def _riga_pypi(nome, vista):
    """Riga PyPI: 429 ambra con «riprovare più tardi», altri errori rossi."""
    if vista.esito.status == 429:
        if vista.retry_avvenuto:
            testo = ("%s non disponibile (HTTP 429): PyPI ha risposto rate-limited, "
                     "1 retry dopo %d secondi senza successo: riprovare più tardi."
                     % (nome, config.RETRY_PYPI_SEC))
        else:
            testo = ("%s non disponibile (HTTP 429): PyPI ha risposto rate-limited: "
                     "riprovare più tardi." % nome)
        return '<p class="rate-riga" style="margin:8px 0 0">%s</p>' % _esc(testo)
    return ('<p class="errore-riga" style="margin:8px 0 0">%s non disponibile (HTTP %s)%s</p>'
            % (_esc(nome), vista.esito.status, _esc(vista.esito.messaggio)))


def _sez_h(data):
    """H) PyPI: card recenti/complessivo/versione; 429 -> badge ambra con retry."""
    rec, compl, meta = data.pypi_recenti, data.pypi_complessivo, data.pypi_meta
    if rec is None and compl is None and meta is None:
        return ("neutro", "non raccolta"), '<p class="nota">Raccolta non eseguita.</p>'
    esiti = [x.esito for x in (rec, compl, meta) if x is not None]
    chiave, etichetta = _stato_sezione(esiti)
    if chiave == "mid" and any(e.status == 429 for e in esiti):
        etichetta = "rate limit 429"
    parti = []
    if rec is None:
        parti.append('<p class="nota">Download recenti: non raccolti.</p>')
    elif rec.esito.ok and isinstance(rec.esito.data, dict):
        parti.append('<p style="margin:0">Download recenti: ultimo giorno <b>%s</b> · '
                     'ultima settimana <b>%s</b> · ultimo mese <b>%s</b>.</p>'
                     % (_testo(rec.last_day), _testo(rec.last_week), _testo(rec.last_month)))
    else:
        parti.append(_riga_pypi("Statistiche «recent»", rec))
    if compl is None:
        parti.append('<p class="nota">Totale complessivo: non raccolto.</p>')
    elif compl.esito.ok and isinstance(compl.esito.data, dict):
        intervallo = ("dal %s al %s" % (compl.date_min, compl.date_max)
                      if compl.date_min and compl.date_max else "intervallo ignoto")
        parti.append('<p style="margin:8px 0 0"><b>Totale complessivo (senza mirror):</b> '
                     '<span class="mono">%s download</span> %s.</p>'
                     % (_esc(compl.totale), _esc(intervallo)))
    else:
        parti.append(_riga_pypi("Totale complessivo", compl))
    if meta is None:
        parti.append('<p class="nota">Versione attuale: non raccolta.</p>')
    elif meta.esito.ok and isinstance(meta.esito.data, dict):
        parti.append('<p style="margin:8px 0 0"><b>Versione attuale:</b> '
                     '<span class="mono">%s</span> · requires_python '
                     '<span class="mono">%s</span> · upload %s.</p>'
                     % (_testo(meta.versione), _testo(meta.requires_python),
                        _testo(data_solo(meta.upload))))
    else:
        parti.append('<p class="errore-riga" style="margin:8px 0 0">Versione attuale: non '
                     'leggibile (HTTP %s)%s</p>'
                     % (meta.esito.status, _esc(meta.esito.messaggio)))
    if any(e.status == 429 for e in esiti):
        bordo = "ambra"
    elif any(not e.ok and e.status != 429 for e in esiti):
        bordo = "rosso"
    else:
        bordo = None
    corpo = _card('PyPI — pacchetto <span class="mono">%s</span>' % _esc(config.PYPI_PACKAGE),
                  "\n".join(parti), bordo)
    return (chiave, etichetta), corpo


def _sez_i(data):
    """I) Citazioni: tabella DOI/citazioni + nota autore; non indicizzato = neutro."""
    oa = data.openalex
    if oa is None:
        return ("neutro", "non raccolta"), '<p class="nota">Raccolta non eseguita.</p>'
    esiti = []
    if oa.autore is not None and oa.autore.esito is not None:
        esiti.append(oa.autore.esito)
    righe = []
    tutti_none = True
    for doi, nome, lav in oa.voci or []:
        if lav is None:
            righe.append([(_esc(doi), "mono dim"), (_esc(nome), None), ("—", "num"),
                          (_badge("b-neutro", "non indicizzato"), "num")])
            continue
        tutti_none = False
        esiti.append(lav.esito)
        if lav.trovato:
            titolo = _esc(_taglia(lav.titolo, 90)) or _esc(nome)
            righe.append([(_esc(doi), "mono dim"), (titolo, None),
                          (_testo(lav.anno), "num"), (_testo(lav.citazioni), "num")])
        else:
            righe.append([(_esc(doi), "mono dim"), (_esc(nome), None), ("—", "num"),
                          (_badge("b-err", "errore (HTTP %s)" % lav.esito.status), "num")])
    corpo = ""
    if oa.voci:
        corpo += _tabella([("DOI Zenodo", None), ("Lavoro", None), ("Anno", "num"),
                           ("Citazioni", "num")], righe)
    if oa.autore is None:
        nota = "Autore: non disponibile (raccolta non eseguita)."
    elif oa.autore.esito.ok and oa.autore.trovato:
        nota = ("Autore (ORCID %s): %s · lavori: %s · citazioni: %s."
                % (config.ORCID, _testo(oa.autore.nome), _testo(oa.autore.lavori),
                   _testo(oa.autore.citazioni)))
    elif oa.autore.esito.ok:
        nota = ("Profilo autore OpenAlex per l'ORCID %s: non ancora trovato "
                "(nessun allarme: è normale per ORCID nuovi)." % config.ORCID)
    else:
        nota = ("Autore: non disponibile (HTTP %s)%s"
                % (oa.autore.esito.status, _esc(oa.autore.esito.messaggio)))
    corpo += '\n<p class="nota">%s</p>' % _esc(nota)
    corpo += ('\n<div class="totale">Record indicizzati: %s su %s · citazioni complessive: '
              '%s</div>' % (_esc(oa.trovati), _esc(len(config.ZENODO_RECORDS)),
                            _esc(oa.citazioni_totali)))
    chiave, etichetta = _stato_sezione(esiti, solo_404_neutro=True)
    if chiave == "ok" and oa.voci and tutti_none:
        chiave, etichetta = "neutro", "non indicizzato"
    return (chiave, etichetta), corpo


def _cella_bus_factor(vista):
    esito = vista.esito
    bf = vista.bus_factor
    if esito is not None and not esito.ok:
        return '<span class="errore-riga">non leggibile (HTTP %s)</span>' % esito.status
    if bf.n:
        parziale = " (parziale, oltre 100)" if bf.parziale else ""
        return ("%s contributor%s (%s, %.0f%%)"
                % (_esc(bf.n), _esc(parziale), _testo(bf.top_login), bf.top_quota))
    return "n/d (nessun contributor)"


def _cella_frequenza(vista):
    fq = vista.frequenza
    if fq.n >= 2:
        return "%d release · media %.1f giorni" % (fq.n, fq.media_sec / 86400.0)
    return "n/d (%d release)" % fq.n


def _cella_issue(vista):
    ei = vista.esito_issue
    if ei is None or not (ei.ok and isinstance(ei.data, list)):
        stato = ei.status if ei is not None else -1
        return '<span class="errore-riga">non leggibili (HTTP %s)</span>' % stato
    if not vista.totali:
        return "n/d (nessuna issue)"
    parziale = " (parziale, oltre 100)" if vista.parziale else ""
    parti = ["%d totali (%d chiuse, closure ratio %.0f%%)%s"
             % (vista.totali, vista.chiuse, vista.closure_ratio or 0.0, parziale)]
    if vista.tempo_mediano_sec is not None:
        parti.append("tempo mediano prima risposta: %s (campione %d issue)"
                     % (_esc(fmt_durata(vista.tempo_mediano_sec)), vista.campione))
    else:
        parti.append("tempo mediano prima risposta: n/d (campione %d)" % vista.campione)
    parti.append("senza risposta: %d su %d" % (vista.senza_risposta, vista.campione))
    if vista.prima_num is not None:
        parti.append("prima issue #%s del %s: «%s»"
                     % (_testo(vista.prima_num), _testo(data_solo(vista.prima_data)),
                        _testo(_taglia(vista.prima_titolo, 70))))
    return "<br>".join(parti)


def _sez_j(data):
    """J) CHAOSS-lite: tabella repo/bus factor/release/issue."""
    if data.chaoss is None:
        return ("neutro", "non raccolta"), '<p class="nota">Raccolta non eseguita.</p>'
    esiti = []
    parziale = False
    righe = []
    for nome, vista in data.chaoss:
        if vista.esito is not None:
            esiti.append(vista.esito)
        if vista.esito_issue is not None:
            esiti.append(vista.esito_issue)
        parziale = parziale or bool(vista.parziale) or bool(vista.bus_factor.parziale)
        righe.append([(_esc(nome), "nome"), (_cella_bus_factor(vista), None),
                      (_cella_frequenza(vista), "dim"), (_cella_issue(vista), "dim")])
    corpo = _tabella([("Repo", None), ("Bus factor", None), ("Frequenza release", None),
                      ("Issue", None)], righe)
    corpo += ('\n<p class="nota">«Bus factor 1» significa: tutto il progetto si regge su '
              'una persona sola. È il valore atteso per un laboratorio individuale; '
              'nessun allarme.</p>')
    return _stato_sezione(esiti, non_eseguita=not data.chaoss, parziale=parziale), corpo


def _voce_hn(vista):
    """Una voce di ricerca Hacker News (etichetta, hit, eventuale top)."""
    if not vista.esito.ok:
        return ('<li><span class="mono">%s</span>: <span class="errore-riga">ricerca non '
                'riuscita (HTTP %s)</span></li>'
                % (_esc(vista.etichetta), vista.esito.status))
    if vista.nb_hits is None:
        return ('<li><span class="mono">%s</span>: <span class="errore-riga">risposta '
                'inattesa</span></li>' % _esc(vista.etichetta))
    voci = list(vista.voci or [])
    if not voci:
        return ('<li><span class="mono">%s</span>: %d hit</li>'
                % (_esc(vista.etichetta), vista.rilevanti))
    prima = voci[0]
    testo = ('<li><span class="mono">%s</span>: %d hit · top: «%s» (%s, %s punti, '
             '%s commenti)</li>'
             % (_esc(vista.etichetta), vista.rilevanti, _testo(_taglia(prima.titolo, 90)),
                _testo(data_solo(prima.created_at)), _testo(prima.punti),
                _testo(prima.commenti)))
    return testo


def _sez_k(data):
    """K) Menzioni esterne: tre card (Hacker News, Ecosyste.ms, Internet Archive)."""
    esiti = []
    cards = []

    hn = data.hn
    if hn is None:
        cards.append(_card('Hacker News <span class="mono dim">(hn.algolia.com)</span>',
                           '<p class="nota">Non raccolto (raccolta non eseguita).</p>'))
    else:
        viste = list(hn.viste or [])
        url_vista = hn.url_vista
        n_ricerche = len(viste) + (1 if url_vista is not None else 0)
        corpo = ('<p style="margin:0">%d ricerche (%d termini + link ai repo) · hit '
                 'rilevanti dopo precisione e dedup: <b>%s</b>.</p>'
                 % (n_ricerche, len(viste), _esc(hn.dedup_totali)))
        lis = []
        for vista in viste:
            esiti.append(vista.esito)
            lis.append(_voce_hn(vista))
        if url_vista is not None:
            esiti.append(url_vista.esito)
            lis.append(_voce_hn(url_vista))
        if lis:
            corpo += '<ul class="lista">%s</ul>' % "".join(lis)
        if not hn.dedup_totali:
            corpo += ('<p class="nota">Nessuna menzione trovata: atteso per un laboratorio '
                      'nuovo; nessuna azione.</p>')
        cards.append(_card('Hacker News <span class="mono dim">(hn.algolia.com)</span>',
                           corpo))

    eco = data.ecosystems
    if eco is None:
        cards.append(_card('Ecosyste.ms <span class="mono dim">(repos.ecosyste.ms, '
                           'packages.ecosyste.ms)</span>',
                           '<p class="nota">Non raccolto (raccolta non eseguita).</p>'))
    else:
        lis = []
        for nome, vista in eco.repos or []:
            if vista is None:
                esiti.append(None)
                lis.append('<li><span class="mono">%s</span>: <span class="errore-riga">'
                           'errore (nessuna vista)</span></li>' % _esc(nome))
                continue
            esiti.append(vista.esito)
            if not vista.esito.ok:
                if vista.esito.status == 404:
                    lis.append('<li><span class="mono">%s</span>: <span class="badge '
                               'b-neutro">non indicizzato (404)</span> — informativo, non è '
                               'un errore.</li>' % _esc(nome))
                else:
                    lis.append('<li><span class="mono">%s</span>: <span class="errore-riga">'
                               'errore HTTP %s%s</span></li>'
                               % (_esc(nome), vista.esito.status, _esc(vista.esito.messaggio)))
                continue
            lis.append('<li><span class="mono">%s</span>: %s stelle · %s fork · %s issue · '
                       'licenza %s · sinc. %s</li>'
                       % (_esc(nome), _testo(vista.stelle), _testo(vista.fork),
                          _testo(vista.issue_aperte), _testo(vista.licenza),
                          _testo(data_solo(vista.sincronizzato))))
        p = eco.pacchetto
        if p is not None:
            esiti.append(p.esito)
            if p.esito.ok:
                versione = ("v" + p.ultima_versione) if p.ultima_versione else "n/d"
                lis.append('<li>Pacchetto <span class="mono">%s</span> (%s): %s del %s · '
                           '%s versioni · dipendenti: %s pacchetti / %s repo</li>'
                           % (_esc(p.nome or config.PYPI_PACKAGE),
                              _esc(config.ECOSYSTEMS_REGISTRY), _esc(versione),
                              _testo(data_solo(p.ultima_data)), _testo(p.versioni),
                              _testo(p.dipendenti_pacchetti), _testo(p.dipendenti_repo)))
            elif p.esito.status == 404:
                lis.append('<li>Pacchetto <span class="mono">%s</span> (%s): <span '
                           'class="badge b-neutro">non indicizzato (404)</span> — '
                           'informativo.</li>'
                           % (_esc(p.nome or config.PYPI_PACKAGE),
                              _esc(config.ECOSYSTEMS_REGISTRY)))
            else:
                lis.append('<li>Pacchetto <span class="mono">%s</span> (%s): <span '
                           'class="errore-riga">errore HTTP %s%s</span></li>'
                           % (_esc(p.nome or config.PYPI_PACKAGE),
                              _esc(config.ECOSYSTEMS_REGISTRY), p.esito.status,
                              _esc(p.esito.messaggio)))
        corpo = ('<ul class="lista">%s</ul>' % "".join(lis)) if lis else \
            '<p class="nota">Nessun repo in raccolta.</p>'
        cards.append(_card('Ecosyste.ms <span class="mono dim">(repos.ecosyste.ms, '
                           'packages.ecosyste.ms)</span>', corpo))

    arch = data.archive
    if arch is None:
        cards.append(_card('Internet Archive <span class="mono dim">(archive.org)</span>',
                           '<p class="nota">Non raccolto (raccolta non eseguita).</p>'))
    else:
        lis = []
        for vista in arch.viste or []:
            esiti.append(vista.esito)
            if not vista.esito.ok:
                lis.append('<li><span class="mono">%s</span>: <span class="errore-riga">'
                           'ricerca non riuscita (HTTP %s)</span></li>'
                           % (_esc(vista.etichetta), vista.esito.status))
                continue
            if vista.num_found is None:
                lis.append('<li><span class="mono">%s</span>: risposta inattesa</li>'
                           % _esc(vista.etichetta))
                continue
            items = list(vista.items or [])
            if not items:
                lis.append('<li><span class="mono">%s</span>: %d item</li>'
                           % (_esc(vista.etichetta), vista.num_found))
                continue
            prima = items[0]
            lis.append('<li><span class="mono">%s</span>: %d item · top: «%s» (%s)</li>'
                       % (_esc(vista.etichetta), vista.num_found,
                          _testo(_taglia(prima.titolo, 90)),
                          _testo(data_solo(prima.data))))
        corpo = ('<ul class="lista">%s</ul>' % "".join(lis)) if lis else \
            '<p class="nota">Nessuna query in raccolta.</p>'
        corpo += ('<p class="nota">I risultati Internet Archive sono match full-text '
                  '(non esatto): molti item possono essere contenuti estranei al progetto.'
                  '</p>')
        cards.append(_card('Internet Archive <span class="mono dim">(archive.org)</span>',
                           corpo))

    non_eseguita = hn is None and eco is None and arch is None
    return _stato_sezione(esiti, non_eseguita=non_eseguita,
                          solo_404_neutro=True), "\n".join(cards)


# ---------------------------------------------------------------- composizione

_SEZIONI = [
    ("A", "a", "Traffico repo"),
    ("B", "b", "Sottomissioni"),
    ("C", "c", "Menzioni GitHub"),
    ("D", "d", "CI / Actions"),
    ("E", "e", "Notifiche"),
    ("F", "f", "Sintesi"),
    ("G", "g", "Zenodo"),
    ("H", "h", "PyPI"),
    ("I", "i", "Citazioni"),
    ("J", "j", "CHAOSS-lite"),
    ("K", "k", "Menzioni esterne"),
]

_FUNZIONI_SEZIONE = {
    "a": _sez_a, "b": _sez_b, "c": _sez_c, "d": _sez_d, "e": _sez_e, "f": _sez_f,
    "g": _sez_g, "h": _sez_h, "i": _sez_i, "j": _sez_j, "k": _sez_k,
}


def _titolo_sezione(identificatore, data):
    if identificatore == "a":
        return "Traffico repo — %d progetti" % len(data.repos)
    if identificatore == "b":
        return "Sottomissioni — JOSS, pyOpenSci"
    if identificatore == "c":
        return "Menzioni GitHub — search API"
    if identificatore == "d":
        return "CI / Actions — ultimi 2 run per workflow"
    if identificatore == "e":
        return "Notifiche GitHub"
    if identificatore == "f":
        return "Sintesi"
    if identificatore == "g":
        return "Zenodo — record pubblici"
    if identificatore == "h":
        return "PyPI — pacchetto %s" % config.PYPI_PACKAGE
    if identificatore == "i":
        return "Citazioni — OpenAlex"
    if identificatore == "j":
        return "CHAOSS-lite — bus factor, release, tempi issue"
    return "Menzioni esterne — Hacker News, Ecosyste.ms, Internet Archive"


def _sezione(lettera, identificatore, titolo, stato, corpo):
    chiave, etichetta = stato
    return ('<section class="sez" id="%s">\n<header>\n'
            '<span class="lettera">%s</span>\n<h2>%s</h2>\n'
            '<span class="stato">%s</span>\n</header>\n%s\n</section>'
            % (identificatore, _esc(lettera), _esc(titolo),
               _badge("b-" + chiave, etichetta), corpo))


def _indice(sezioni):
    voci = []
    for lettera, identificatore, _titolo, titolo_indice, chiave, _etichetta, _corpo in sezioni:
        voci.append('<li><a href="#%s">%s%s</a></li>'
                    % (identificatore, _pallino(chiave),
                       _esc(lettera + " · " + titolo_indice)))
    return ('<nav class="indice">\n<h2>Indice — clicca una sezione</h2>\n<ul>\n%s\n</ul>\n'
            '</nav>' % "\n".join(voci))


def _footer(data, path):
    cont = data.contatori
    if cont is not None:
        rate = "%s residui su %s" % (cont.rate_remaining, cont.rate_limit)
        chiamate = cont.chiamate
    else:
        rate = "n/d"
        chiamate = "n/d"
    righe = ['<div class="riga">Rate limit GitHub (ultima chiamata): %s · Chiamate HTTP '
             'totali: %s (incluse le ripetizioni da retry)</div>' % (_esc(rate), _esc(chiamate))]
    if path:
        testo_path = str(path)
        if testo_path.lower().endswith(".html"):
            righe.append('<div class="riga">Copia testuale salvata in: <span class="mono">'
                         '%s</span></div>' % _esc(testo_path[:-5] + ".txt"))
    righe.append('<div class="firma">Report generato localmente · sola lettura · nessuna '
                 'credenziale mostrata · N47Lens %s</div>' % _esc(_VERSIONE))
    return '<footer>\n%s\n</footer>' % "\n".join(righe)


def _head(titolo):
    return ('<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            '<title>%s</title>\n%s\n<style>\n%s\n</style>\n</head>'
            % (_esc(titolo), _FONTS, _CSS))


def costruisci_html(data, path=None):
    """Pagina HTML completa (pura): data -> stessa stringa; path solo per la riga .txt."""
    calcolate = []
    for lettera, identificatore, titolo_indice in _SEZIONI:
        stato, corpo = _FUNZIONI_SEZIONE[identificatore](data)
        chiave, etichetta = stato
        calcolate.append((lettera, identificatore,
                          _titolo_sezione(identificatore, data), titolo_indice,
                          chiave, etichetta, corpo))
    indice = _indice(calcolate)
    corpo_sezioni = "\n".join(
        _sezione(lettera, identificatore, titolo, (chiave, etichetta), corpo)
        for lettera, identificatore, titolo, _ti, chiave, etichetta, corpo in calcolate)
    avvio = data.avvio.strftime("%Y-%m-%d %H:%M") if data.avvio is not None else "n/d"
    return "\n".join([
        "<!doctype html>",
        '<html lang="it">',
        _head("N47Lens — Report del %s" % avvio),
        "<body>",
        _header(),
        "<main>",
        _hero(data),
        _riquadro_azioni(data.azioni),
        _kpi_testa(data),
        indice,
        corpo_sezioni,
        _footer(data, path),
        "</main>",
        "</body>",
        "</html>",
        "",
    ])


def render_html(data, path):
    """Scrive la pagina su path (utf-8, newline LF) e ritorna la stringa scritta."""
    testo = costruisci_html(data, path)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(testo)
    return testo
