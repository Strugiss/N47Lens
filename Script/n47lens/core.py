# -*- coding: utf-8 -*-
"""Trasporto HTTP con retry/sleep/timeout/backoff, lettura .env, contatori ed errori (F1). Non stampa nulla."""

import datetime
import json
import time
from dataclasses import dataclass
from urllib.parse import urlencode

from . import config

try:
    import requests
    HAVE_REQUESTS = True
except ImportError:
    HAVE_REQUESTS = False
    import urllib.error
    import urllib.request


def parse_env(path):
    env = {}
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            for raw in f:
                line = raw.strip()
                if not line or line.startswith("#"):
                    continue
                if line.startswith("export "):
                    line = line[7:]
                if "=" not in line:
                    continue
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip().strip('"').strip("'")
    except OSError as e:
        return env, "[ERRORE] Impossibile leggere .env: %s" % e
    return env, None


def parse_env_any(paths):
    """Legge il primo file disponibile; accetta KEY=VALUE o un token nudo.

    Un file con una sola riga senza '=' è trattato come token unico e usato
    sia per GITHUB_TOKEN sia per GH_NOTIF_TOKEN. Restituisce (env, path, errore).
    """
    ultimo_errore = None
    for path in paths:
        env, errore = parse_env(path)
        if errore:
            ultimo_errore = errore
            continue
        if env:
            return env, path, None
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                contenuto = f.read().strip()
        except OSError as e:
            ultimo_errore = "[ERRORE] Impossibile leggere .env: %s" % e
            continue
        if contenuto and "=" not in contenuto and "\n" not in contenuto:
            return ({"GITHUB_TOKEN": contenuto, "GH_NOTIF_TOKEN": contenuto},
                    path, None)
        ultimo_errore = "[ERRORE] Nessuna chiave riconosciuta in %s" % path
    return {}, None, ultimo_errore or "[ERRORE] Nessun file .env trovato"


def build_url(url, params):
    if params:
        sep = "&" if "?" in url else "?"
        url = url + sep + urlencode(params)
    return url


class Contatori:
    def __init__(self):
        self.chiamate = 0
        self.rate_remaining = "?"
        self.rate_limit = "?"
        self.log_scaricati = 0

    def nuova_chiamata(self):
        self.chiamate += 1

    def aggiorna_rate(self, headers):
        try:
            rem = headers.get("X-RateLimit-Remaining") or headers.get("x-ratelimit-remaining")
            lim = headers.get("X-RateLimit-Limit") or headers.get("x-ratelimit-limit")
            if rem:
                self.rate_remaining = rem
            if lim:
                self.rate_limit = lim
        except Exception:
            pass

    def preleva_log(self):
        if self.log_scaricati >= config.MAX_LOG:
            return False
        self.log_scaricati += 1
        return True


@dataclass
class Esito:
    status: int
    data: object = None
    headers: dict | None = None

    @property
    def ok(self):
        return self.status == 200

    @property
    def messaggio(self):
        return api_msg(self.data)


class ClientHttp:
    def __init__(self, contatori, sleep=None, timeout=None, backoff=None):
        self.contatori = contatori
        self.sleep = config.SLEEP if sleep is None else sleep
        self.timeout = config.TIMEOUT_SEC if timeout is None else timeout
        self.backoff = config.BACKOFF_SEC if backoff is None else backoff

    def get(self, url, token=None, params=None, raw_text=False, retry=True, non_github=False):
        url = build_url(url, params)
        if non_github:
            headers = {"Accept": "application/json", "User-Agent": "N47Lens/1.0.0"}
        else:
            headers = {
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
                "User-Agent": "N47Lens/1.0.0",
            }
            if token:
                headers["Authorization"] = "Bearer " + token
        st, data, hdrs = self._una_chiamata(url, headers, raw_text)
        if retry and (st == 429 or (isinstance(st, int) and st >= 500)):
            time.sleep(self.backoff)
            st2, data2, hdrs2 = self._una_chiamata(url, headers, raw_text)
            if st2 != -1:
                return Esito(st2, data2, hdrs2)
        return Esito(st, data, hdrs)

    def _una_chiamata(self, url, headers, raw_text):
        time.sleep(self.sleep)
        self.contatori.nuova_chiamata()
        if HAVE_REQUESTS:
            try:
                r = requests.get(url, headers=headers, timeout=self.timeout, allow_redirects=True)
                self.contatori.aggiorna_rate(dict(r.headers))
                if raw_text:
                    return r.status_code, r.text, dict(r.headers)
                try:
                    return r.status_code, r.json(), dict(r.headers)
                except ValueError:
                    return r.status_code, None, dict(r.headers)
            except Exception as e:
                return -1, {"message": str(e)}, {}
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                body = resp.read().decode("utf-8", "replace")
                status = resp.status
                hdrs = dict(resp.headers)
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")
            status = e.code
            hdrs = dict(e.headers)
        except Exception as e:
            return -1, {"message": str(e)}, {}
        self.contatori.aggiorna_rate(hdrs)
        if raw_text:
            return status, body, hdrs
        try:
            return status, json.loads(body), hdrs
        except ValueError:
            return status, None, hdrs


def api_msg(data):
    if isinstance(data, dict) and data.get("message"):
        return ": " + str(data["message"])[:160]
    return ""


def parse_dt(s):
    if not s:
        return None
    try:
        return datetime.datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except Exception:
        return None
