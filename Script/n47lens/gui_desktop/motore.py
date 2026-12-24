# -*- coding: utf-8 -*-
"""Motore di esecuzione della GUI desktop (D20): thread worker + coda eventi.

Zero Tk, zero stampa. Il main thread legge `self.eventi` (queue.Queue) e
aggiorna i widget; un run alla volta. Eventi immessi in coda:

  ("fase", nome, indice, 11)    a ogni `on_step` (indice 1..11)
  ("fatto", risultato)          `runner.RisultatoRun` (testo + HTML in memoria)
  ("errore", "Tipo: messaggio") su eccezione

Il token viaggia solo dentro `env`/`client`, mai negli eventi.
"""

import queue
import threading

from .. import config, core, runner
from .modello import TOTALE_FASI


class Motore:
    """Esegue `runner.esegui` in un thread daemon, un run alla volta."""

    def __init__(self, client=None):
        self.eventi = queue.Queue()
        self._client = client
        self._lock = threading.Lock()
        self._in_corso = False
        self._thread = None

    def in_corso(self) -> bool:
        """True mentre un run e' in esecuzione."""
        with self._lock:
            return self._in_corso

    def avvia(self, config_dict, env, client=None) -> bool:
        """Avvia un run; False se un run e' gia' in corso."""
        with self._lock:
            if self._in_corso:
                return False
            self._in_corso = True
        self._thread = threading.Thread(
            target=self._esegui, args=(config_dict, dict(env), client),
            daemon=True)
        self._thread.start()
        return True

    def _esegui(self, config_dict, env, client):
        try:
            config.apply_config(config_dict)
            usato = client if client is not None else self._client
            if usato is None:
                usato = core.ClientHttp(core.Contatori())
            usato.token = env.get("GITHUB_TOKEN") or ""
            contatore = {"n": 0}

            def on_step(nome):
                contatore["n"] += 1
                self.eventi.put(("fase", nome, contatore["n"], TOTALE_FASI))

            risultato = runner.esegui(env, usato, report_path="",
                                      on_step=on_step)
            self.eventi.put(("fatto", risultato))
        except Exception as exc:
            self.eventi.put(("errore", "%s: %s" % (type(exc).__name__, exc)))
        finally:
            with self._lock:
                self._in_corso = False
