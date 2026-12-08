# -*- coding: utf-8 -*-
"""Test GUI locale: solo loopback, CSRF, token mai in risposta. ZERO rete esterna."""

import http.client
import json
import os
import sys
import threading

QUI = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(os.path.dirname(QUI), "Script")
if SCRIPT not in sys.path:
    sys.path.insert(0, SCRIPT)

from n47lens import config, gui  # noqa: E402

TOML_VALIDO = """[report]
title = "N47Lens"
language = "it"

[github]
owner = "Strugiss"
repos = ["N47Lens"]

[pypi]
package = "n47lens"

[zenodo]
records = []

[openalex]
mailto = "a@b.c"
orcid = "0000-0000-0000-0000"

[mentions]
terms = []

[archive]
queries = []
"""


def _server(tmp_path):
    cfg = tmp_path / "n47lens.toml"
    cfg.write_text(TOML_VALIDO, encoding="utf-8")
    server = gui.crea_server(str(cfg), port=0)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, cfg


def _richiesta(port, metodo, percorso, corpo=None, csrf=None, host=None):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    headers = {}
    if corpo is not None:
        corpo = json.dumps(corpo).encode("utf-8")
        headers["Content-Type"] = "application/json"
        headers["Content-Length"] = str(len(corpo))
    if csrf:
        headers["X-N47Lens-CSRF"] = csrf
    if host:
        headers["Host"] = host
    conn.request(metodo, percorso, body=corpo, headers=headers)
    risposta = conn.getresponse()
    testo = risposta.read().decode("utf-8")
    conn.close()
    return risposta.status, testo


def test_pagina_e_stato_senza_token(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "ENV_PATHS", [str(tmp_path / "nessuno.env")])
    server, _cfg = _server(tmp_path)
    try:
        port = server.server_port
        stato, pagina = _richiesta(port, "GET", "/")
        assert stato == 200
        assert "N47Lens" in pagina
        stato, corpo = _richiesta(port, "GET", "/api/state")
        assert stato == 200
        dati = json.loads(corpo)
        assert dati["token_github"] is False
        assert dati["csrf"]
        assert "token" not in dati
    finally:
        server.shutdown()
        server.server_close()


def test_token_senza_csrf_rifiutato(tmp_path):
    server, _cfg = _server(tmp_path)
    try:
        stato, _ = _richiesta(server.server_port, "POST", "/api/token",
                              {"token": "segreto123"})
        assert stato == 403
    finally:
        server.shutdown()
        server.server_close()


def test_token_impostato_e_mai_restituito(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "ENV_PATHS", [str(tmp_path / "nessuno.env")])
    server, _cfg = _server(tmp_path)
    try:
        port = server.server_port
        _, corpo = _richiesta(port, "GET", "/api/state")
        csrf = json.loads(corpo)["csrf"]
        stato, _ = _richiesta(port, "POST", "/api/token",
                              {"token": "segreto123"}, csrf=csrf)
        assert stato == 200
        _, corpo = _richiesta(port, "GET", "/api/state")
        assert json.loads(corpo)["token_github"] is True
        assert "segreto123" not in corpo
    finally:
        server.shutdown()
        server.server_close()


def test_config_valida_e_salva(tmp_path):
    server, cfg = _server(tmp_path)
    try:
        port = server.server_port
        _, corpo = _richiesta(port, "GET", "/api/state")
        csrf = json.loads(corpo)["csrf"]
        stato, _ = _richiesta(port, "PUT", "/api/config",
                              {"toml": TOML_VALIDO}, csrf=csrf)
        assert stato == 200
        assert cfg.read_text(encoding="utf-8") == TOML_VALIDO
        stato, _ = _richiesta(port, "PUT", "/api/config",
                              {"toml": "[github]\nrepos = \"abc\"\n"}, csrf=csrf)
        assert stato == 400
    finally:
        server.shutdown()
        server.server_close()


def test_host_non_loopback_rifiutato(tmp_path):
    server, _cfg = _server(tmp_path)
    try:
        stato, _ = _richiesta(server.server_port, "GET", "/api/state",
                              host="evil.example")
        assert stato == 403
    finally:
        server.shutdown()
        server.server_close()
