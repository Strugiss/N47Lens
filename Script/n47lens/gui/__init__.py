# -*- coding: utf-8 -*-
"""GUI web locale di N47Lens (F9-F10): solo loopback, nessun token nel browser.

API:
  GET  /api/state           stato + csrf (mai il token)
  GET  /api/config          TOML corrente
  PUT  /api/config          valida e salva il TOML
  POST /api/token           imposta GITHUB_TOKEN (memoria o ~/.config/n47lens/.env)
  POST /api/run             avvia la raccolta (un run alla volta)
  GET  /api/run             stato/progresso
  GET  /api/report.txt|html risultato del run
"""

import argparse
import json
import os
import secrets
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .. import __version__, config, core, runner

LIMITE_BODY = 256 * 1024


class RunStore:
    """Un run alla volta, in un thread; risultato tenuto in memoria."""

    def __init__(self):
        self._lock = threading.Lock()
        self._thread = None
        self._stato = "idle"
        self._fase = ""
        self._indice = 0
        self._totale = 11
        self._errore = ""
        self._risultato = None
        self._token = ""

    def token(self):
        with self._lock:
            return self._token

    def imposta_token(self, token):
        with self._lock:
            self._token = token or ""

    def stato(self):
        with self._lock:
            return {
                "stato": self._stato,
                "fase": self._fase,
                "indice": self._indice,
                "totale": self._totale,
                "errore": self._errore,
            }

    def risultato(self):
        with self._lock:
            return self._risultato

    def avvia(self, config_path, env):
        with self._lock:
            if self._stato == "running":
                return False
            self._stato = "running"
            self._fase = ""
            self._indice = 0
            self._errore = ""
            self._risultato = None
        self._thread = threading.Thread(
            target=self._esegui, args=(config_path, dict(env)), daemon=True)
        self._thread.start()
        return True

    def _step(self, nome):
        with self._lock:
            self._fase = nome
            self._indice += 1

    def _esegui(self, config_path, env):
        try:
            config.apply_config(config.load_config(config_path))
            client = core.ClientHttp(core.Contatori())
            client.token = env.get("GITHUB_TOKEN") or ""
            risultato = runner.esegui(
                env, client, report_path="", on_step=self._step)
            with self._lock:
                self._risultato = risultato
                self._stato = "done"
                self._fase = "K"
                self._indice = self._totale
        except Exception as exc:
            with self._lock:
                self._errore = "%s: %s" % (type(exc).__name__, exc)
                self._stato = "error"


def _env_locale(store):
    env, _path, _errore = core.parse_env_any(config.ENV_PATHS)
    token = store.token()
    if token:
        env["GITHUB_TOKEN"] = token
    return env


def _env_file():
    return Path.home() / ".config" / "n47lens" / ".env"


def _scrivi_token(token):
    path = _env_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    righe = []
    if path.exists():
        righe = path.read_text(encoding="utf-8").splitlines()
    trovate = False
    for i, riga in enumerate(righe):
        if riga.strip().startswith("GITHUB_TOKEN="):
            righe[i] = "GITHUB_TOKEN=" + token
            trovate = True
    if not trovate:
        righe.append("GITHUB_TOKEN=" + token)
    tmp = path.with_suffix(".tmp")
    tmp.write_text("\n".join(righe) + "\n", encoding="utf-8")
    os.replace(tmp, path)
    return str(path)


PAGINA = """<!doctype html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>N47Lens __VERSION__</title>
<style>
:root{--bg:#f7f6f2;--card:#fff;--testo:#1a1a1a;--muted:#4a4a4a;--ambra:#f0b429;--ambra-t:#8a6118;--bordo:#e3ded2;--mono:ui-monospace,Consolas,monospace;--sans:system-ui,"Segoe UI",sans-serif}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--testo);font:14px/1.5 var(--sans)}
header{display:flex;align-items:center;gap:12px;padding:12px 20px;background:var(--card);border-bottom:1px solid var(--bordo)}
.brand{font-weight:700}.brand span{color:var(--ambra-t)}
.pill{font:11px var(--mono);padding:5px 9px;border:1px solid var(--bordo);border-radius:999px;color:var(--muted);background:var(--bg)}
.pill.ok{border-color:#bfe3bf;background:#eef8ee;color:#16651a}.pill.no{border-color:#f3d9a4;background:#fff8e6;color:var(--ambra-t)}
main{max-width:980px;margin:0 auto;padding:22px 20px 40px}
.card{background:var(--card);border:1px solid var(--bordo);border-radius:12px;margin-bottom:16px}
.card h2{margin:0;padding:13px 16px;font-size:14px;border-bottom:1px solid var(--bordo)}
.card .body{padding:16px}
label{display:block;font-size:12px;font-weight:600;color:var(--muted);margin:10px 0 5px;text-transform:uppercase}
input,textarea{width:100%;border:1px solid var(--bordo);border-radius:8px;padding:9px 10px;font:13px var(--sans);background:#fff}
textarea{min-height:220px;font-family:var(--mono);font-size:12.5px}
.btn{border:1px solid var(--bordo);background:var(--card);border-radius:8px;padding:9px 13px;font:600 13px var(--sans);cursor:pointer}
.btn.primary{background:var(--ambra);border-color:var(--ambra);color:#101014}
.btn.dark{background:#1f1f1f;border-color:#1f1f1f;color:#fff}
.row{display:flex;gap:8px;flex-wrap:wrap;margin-top:12px}
.msg{margin-top:10px;padding:9px 11px;border-radius:8px;font-size:12.5px;display:none}
.msg.ok{display:block;background:#eef8ee;border:1px solid #bfe3bf;color:#16651a}
.msg.err{display:block;background:#fdecec;border:1px solid #f3c2c2;color:#8a1f1f}
pre{background:#fff;border:1px solid var(--bordo);border-radius:10px;padding:12px;max-height:360px;overflow:auto;font:12px var(--mono);white-space:pre-wrap}
.bar{height:9px;background:#ece8dd;border-radius:999px;overflow:hidden;margin-top:10px}
.bar i{display:block;height:100%;width:0;background:linear-gradient(90deg,var(--ambra),#b87333)}
.steps{display:grid;grid-template-columns:repeat(11,1fr);gap:4px;margin-top:6px}
.steps span{text-align:center;font:10px var(--mono);color:var(--muted);padding:4px 0;border:1px solid var(--bordo);border-radius:5px;background:var(--bg)}
.steps span.done{background:#eef8ee;border-color:#bfe3bf;color:#16651a}.steps span.now{background:var(--ambra);border-color:var(--ambra);color:#101014;font-weight:700}
.hint{color:var(--muted);font-size:12.5px}
</style>
</head>
<body>
<header>
  <div class="brand">N47<span>Lens</span> <span class="pill">__VERSION__</span></div>
  <span class="pill" id="pill-git">GITHUB_TOKEN: ...</span>
  <span class="pill" id="pill-notif">GH_NOTIF_TOKEN: ...</span>
  <span class="pill">GUI locale · 127.0.0.1</span>
</header>
<main>
  <div class="card"><h2>Token GitHub</h2><div class="body">
    <p class="hint">Il token resta in questo processo o nel file locale; non viene mai mostrato né inviato al browser.</p>
    <label>Token (fine-grained, sola lettura)</label>
    <input type="password" id="token" autocomplete="off" placeholder="github_pat_...">
    <label><input type="checkbox" id="salva"> Salva in ~/.config/n47lens/.env (in chiaro, solo per te)</label>
    <div class="row"><button class="btn primary" id="btn-token">Imposta token</button></div>
    <div class="msg" id="msg-token"></div>
  </div></div>

  <div class="card"><h2>Configurazione</h2><div class="body">
    <p class="hint">TOML della configurazione. "Salva" valida e scrive il file.</p>
    <textarea id="toml" spellcheck="false"></textarea>
    <div class="row"><button class="btn primary" id="btn-salva">Salva configurazione</button></div>
    <div class="msg" id="msg-config"></div>
  </div></div>

  <div class="card"><h2>Raccolta</h2><div class="body">
    <div class="row"><button class="btn dark" id="btn-run">Avvia raccolta</button></div>
    <div class="bar"><i id="bar"></i></div>
    <div class="steps" id="steps"></div>
    <div class="msg" id="msg-run"></div>
  </div></div>

  <div class="card"><h2>Report</h2><div class="body">
    <div class="row">
      <button class="btn" id="btn-txt">Scarica .txt</button>
      <button class="btn" id="btn-html">Scarica .html</button>
    </div>
    <pre id="preview">Nessun run ancora.</pre>
  </div></div>
</main>
<script>
const CSRF = "__CSRF__";
const STEP = "ABCDEFGHIJK";
const $ = id => document.getElementById(id);
function msg(id, testo, ok){ const e=$(id); e.textContent=testo; e.className="msg "+(ok?"ok":"err"); }
async function api(url, opts){ const r=await fetch(url, opts); const t=await r.text(); let j=null; try{j=JSON.parse(t)}catch(e){} if(!r.ok) throw new Error((j&&j.errore)||t||("HTTP "+r.status)); return j||t; }
let doneOnce=false;
function aggiornaStato(s){
  $("pill-git").textContent = "GITHUB_TOKEN: " + (s.token_github?"presente":"assente");
  $("pill-git").className = "pill " + (s.token_github?"ok":"no");
  $("pill-notif").textContent = "GH_NOTIF_TOKEN: " + (s.token_notif?"presente":"assente");
  $("pill-notif").className = "pill " + (s.token_notif?"ok":"no");
  const r=s.run||{}; const idx=r.indice||0;
  $("bar").style.width = Math.round(100*idx/(r.totale||11)) + "%";
  $("steps").innerHTML = STEP.split("").map((c,i)=>`<span class="${i<idx?"done":(i===idx?"now":"")}">${c}</span>`).join("");
  if(r.stato==="error") msg("msg-run", "Errore: "+r.errore, false);
  if(r.stato==="done" && !doneOnce){
    doneOnce=true;
    fetch("/api/report.txt").then(x=>x.text()).then(t=>{$("preview").textContent=t}).catch(()=>{});
  }
  if(r.stato!=="done") doneOnce=false;
  if(r.stato==="done") msg("msg-run", "Raccolta completata.", true);
  if(r.stato==="running") msg("msg-run", "Raccolta in corso… fase "+(r.fase||"")+" ("+idx+"/"+(r.totale||11)+")", true);
}
async function stato(){ try{ aggiornaStato(await api("/api/state")) }catch(e){ msg("msg-run", "Server non raggiungibile: "+e.message, false) } }
async function caricaConfig(){ try{ const c=await api("/api/config"); $("toml").value=c.toml||"" }catch(e){ msg("msg-config", e.message, false) } }
$("btn-token").onclick = async () => {
  const token=$("token").value.trim(); if(!token){ msg("msg-token","Incolla un token.",false); return; }
  try{ const r=await api("/api/token",{method:"POST",headers:{"Content-Type":"application/json","X-N47Lens-CSRF":CSRF},body:JSON.stringify({token,salva:$("salva").checked})}); msg("msg-token", r.salvato?("Token salvato in "+r.percorso):"Token impostato per questa sessione.", true); $("token").value=""; stato(); }catch(e){ msg("msg-token",e.message,false) }
};
$("btn-salva").onclick = async () => {
  try{ const r=await api("/api/config",{method:"PUT",headers:{"Content-Type":"application/json","X-N47Lens-CSRF":CSRF},body:JSON.stringify({toml:$("toml").value})}); msg("msg-config", r.messaggio||"Configurazione salvata.", true); }catch(e){ msg("msg-config",e.message,false) }
};
$("btn-run").onclick = async () => {
  try{ await api("/api/run",{method:"POST",headers:{"Content-Type":"application/json","X-N47Lens-CSRF":CSRF},body:"{}"}); msg("msg-run","Raccolta avviata.",true); stato(); }catch(e){ msg("msg-run",e.message,false) }
};
$("btn-txt").onclick = () => location.href="/api/report.txt";
$("btn-html").onclick = () => location.href="/api/report.html";
setInterval(stato, 1500);
stato(); caricaConfig();
</script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    store = None
    config_path = ""
    csrf = ""

    def log_message(self, fmt, *args):
        sys.stderr.write("%s %s\n" % (self.command, self.path.split("?")[0]))

    def _host_ok(self):
        porta = self.server.server_port
        host = (self.headers.get("Host") or "").lower()
        return host in ("127.0.0.1:%d" % porta, "localhost:%d" % porta,
                        "[::1]:%d" % porta)

    def _origin_ok(self):
        origine = self.headers.get("Origin")
        if not origine:
            return True
        porta = self.server.server_port
        return origine.rstrip("/") in (
            "http://127.0.0.1:%d" % porta, "http://localhost:%d" % porta,
            "http://[::1]:%d" % porta)

    def _csrf_ok(self):
        return self.headers.get("X-N47Lens-CSRF") == self.csrf

    def _json(self, codice, oggetto):
        corpo = json.dumps(oggetto, ensure_ascii=False).encode("utf-8")
        self.send_response(codice)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(corpo)

    def _testo(self, codice, testo, tipo="text/plain; charset=utf-8", scarica=None):
        corpo = testo.encode("utf-8")
        self.send_response(codice)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(corpo)))
        if scarica:
            self.send_header("Content-Disposition", 'attachment; filename="%s"' % scarica)
        self.end_headers()
        self.wfile.write(corpo)

    def _leggi_json(self):
        lunghezza = int(self.headers.get("Content-Length") or 0)
        if lunghezza > LIMITE_BODY:
            raise ValueError("corpo troppo grande")
        if self.headers.get("Content-Type", "").split(";")[0] != "application/json":
            raise ValueError("Content-Type deve essere application/json")
        return json.loads(self.rfile.read(lunghezza) or b"{}")

    def _guardia(self):
        if not self._host_ok():
            self._json(403, {"errore": "Host non consentito"})
            return False
        if not self._origin_ok():
            self._json(403, {"errore": "Origin non consentito"})
            return False
        return True

    def do_GET(self):
        if not self._guardia():
            return
        percorso = self.path.split("?")[0]
        if percorso == "/":
            pagina = PAGINA.replace("__CSRF__", self.csrf).replace(
                "__VERSION__", __version__)
            self._testo(200, pagina, "text/html; charset=utf-8")
            return
        if percorso == "/api/state":
            env = _env_locale(self.store)
            self._json(200, {
                "versione": __version__,
                "config_path": self.config_path,
                "token_github": bool(env.get("GITHUB_TOKEN")),
                "token_notif": bool(env.get("GH_NOTIF_TOKEN")),
                "csrf": self.csrf,
                "run": self.store.stato(),
            })
            return
        if percorso == "/api/config":
            try:
                testo = Path(self.config_path).read_text(encoding="utf-8")
            except OSError:
                testo = ""
            self._json(200, {"path": self.config_path, "toml": testo})
            return
        if percorso == "/api/run":
            self._json(200, self.store.stato())
            return
        if percorso == "/api/report.txt":
            risultato = self.store.risultato()
            if risultato is None:
                self._json(404, {"errore": "nessun report"})
                return
            self._testo(200, risultato.testo, scarica="n47lens-report.txt")
            return
        if percorso == "/api/report.html":
            risultato = self.store.risultato()
            if risultato is None or not risultato.html:
                self._json(404, {"errore": "nessun report HTML"})
                return
            self._testo(200, risultato.html, "text/html; charset=utf-8",
                        scarica="n47lens-report.html")
            return
        self._json(404, {"errore": "non trovato"})

    def do_POST(self):
        if not self._guardia():
            return
        if not self._csrf_ok():
            self._json(403, {"errore": "CSRF non valido"})
            return
        percorso = self.path.split("?")[0]
        try:
            dati = self._leggi_json()
        except Exception as exc:
            self._json(400, {"errore": str(exc)})
            return
        if percorso == "/api/token":
            token = str(dati.get("token") or "").strip()
            if not token:
                self._json(400, {"errore": "token vuoto"})
                return
            self.store.imposta_token(token)
            if dati.get("salva"):
                try:
                    percorso_env = _scrivi_token(token)
                except OSError as exc:
                    self._json(500, {"errore": "salvataggio fallito: %s" % exc})
                    return
                self._json(200, {"salvato": True, "percorso": percorso_env})
            else:
                self._json(200, {"salvato": False})
            return
        if percorso == "/api/run":
            if not Path(self.config_path).exists():
                self._json(400, {"errore": "configurazione assente"})
                return
            env = _env_locale(self.store)
            if not env.get("GITHUB_TOKEN"):
                self._json(400, {"errore": "GITHUB_TOKEN assente: imposta il token"})
                return
            if not self.store.avvia(self.config_path, env):
                self._json(409, {"errore": "un run è già in corso"})
                return
            self._json(200, {"avviato": True})
            return
        self._json(404, {"errore": "non trovato"})

    def do_PUT(self):
        if not self._guardia():
            return
        if not self._csrf_ok():
            self._json(403, {"errore": "CSRF non valido"})
            return
        if self.path.split("?")[0] != "/api/config":
            self._json(404, {"errore": "non trovato"})
            return
        try:
            dati = self._leggi_json()
            import tomllib
            modello = tomllib.loads(str(dati.get("toml") or ""))
            diagnostica = config.valida(modello)
        except Exception as exc:
            self._json(400, {"errore": "TOML non valido: %s" % exc})
            return
        if diagnostica.errori:
            self._json(400, {"errore": "Configurazione non valida", "errori": diagnostica.errori})
            return
        try:
            percorso = Path(self.config_path)
            temporaneo = percorso.with_suffix(percorso.suffix + ".tmp")
            temporaneo.write_text(str(dati.get("toml") or ""), encoding="utf-8")
            os.replace(temporaneo, percorso)
        except OSError as exc:
            self._json(500, {"errore": "scrittura fallita: %s" % exc})
            return
        self._json(200, {"messaggio": "Configurazione salvata.", "avvisi": diagnostica.avvisi})
        return


def crea_server(config_path, host="127.0.0.1", port=8765):
    if host not in ("127.0.0.1", "localhost", "::1"):
        raise ValueError("la GUI ascolta solo su loopback (127.0.0.1)")
    store = RunStore()
    Handler.store = store
    Handler.config_path = str(config_path)
    Handler.csrf = secrets.token_urlsafe(32)
    server = ThreadingHTTPServer((host, port), Handler)
    server.daemon_threads = True
    return server


def avvia(argv=None):
    parser = argparse.ArgumentParser(prog="n47lens gui")
    parser.add_argument("--config", default="n47lens.toml")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args(argv)
    try:
        server = crea_server(args.config, args.host, args.port)
    except ValueError as exc:
        print("ERRORE: %s" % exc)
        return 2
    url = "http://%s:%d/" % (args.host, server.server_port)
    print("N47Lens GUI: %s (solo locale)" % url)
    if not args.no_browser:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.shutdown()
        server.server_close()
    return 0
