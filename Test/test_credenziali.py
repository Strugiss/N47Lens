# -*- coding: utf-8 -*-
"""Test F2 (0.3.0): credenziali condivise tra GUI web e GUI desktop.

Coprono `percorso_env`, `percorsi_lettura` (con e senza frozen), `leggi_env`
(file -> ambiente -> memoria), `scrivi_token` (aggiornamento, aggiunta,
conservazione delle altre righe, atomico, 0600 su POSIX) e il round-trip
scrivi -> leggi. ZERO rete: solo `tmp_path` e monkeypatch.
"""

import os
import stat
import sys
from pathlib import Path

QUI = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(os.path.dirname(QUI), "Script")
if SCRIPT not in sys.path:
    sys.path.insert(0, SCRIPT)

from n47lens import config, credenziali  # noqa: E402

TOKEN = "ghp_TESTONLY_credenziali_0123456789"
TOKEN_NUOVO = "ghp_TESTONLY_credenziali_nuovo_9876"


def test_percorso_env_standard():
    assert credenziali.percorso_env() == Path.home() / ".config" / "n47lens" / ".env"


def test_percorsi_lettura_senza_frozen(monkeypatch, tmp_path):
    attesi = [str(tmp_path / "uno.env"), str(tmp_path / "due.env")]
    monkeypatch.setattr(config, "ENV_PATHS", list(attesi))
    monkeypatch.delattr(sys, "frozen", raising=False)
    assert credenziali.percorsi_lettura() == attesi


def test_percorsi_lettura_con_frozen(monkeypatch, tmp_path):
    eseguibile = tmp_path / "cartella" / "N47Lens.exe"
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", str(eseguibile))
    monkeypatch.setattr(config, "ENV_PATHS", [str(tmp_path / "config.env")])
    percorsi = credenziali.percorsi_lettura()
    assert percorsi[0] == str(tmp_path / "cartella" / ".env")
    assert percorsi[1:] == [str(tmp_path / "config.env")]


def test_leggi_env_file(monkeypatch, tmp_path):
    file_env = tmp_path / ".env"
    file_env.write_text(
        "GITHUB_TOKEN=%s\nGH_NOTIF_TOKEN=notif-file\n" % TOKEN, encoding="utf-8")
    monkeypatch.setattr(config, "ENV_PATHS", [str(file_env)])
    monkeypatch.delenv("GITHUB_TOKEN", raising=False)
    monkeypatch.delenv("GH_NOTIF_TOKEN", raising=False)
    env = credenziali.leggi_env()
    assert env["GITHUB_TOKEN"] == TOKEN
    assert env["GH_NOTIF_TOKEN"] == "notif-file"


def test_leggi_env_ambiente_vince_sul_file(monkeypatch, tmp_path):
    file_env = tmp_path / ".env"
    file_env.write_text("GITHUB_TOKEN=dal-file\n", encoding="utf-8")
    monkeypatch.setattr(config, "ENV_PATHS", [str(file_env)])
    monkeypatch.setenv("GITHUB_TOKEN", "dall-ambiente")
    monkeypatch.delenv("GH_NOTIF_TOKEN", raising=False)
    env = credenziali.leggi_env()
    assert env["GITHUB_TOKEN"] == "dall-ambiente"


def test_leggi_env_memoria_vince_su_tutto(monkeypatch, tmp_path):
    file_env = tmp_path / ".env"
    file_env.write_text("GITHUB_TOKEN=dal-file\n", encoding="utf-8")
    monkeypatch.setattr(config, "ENV_PATHS", [str(file_env)])
    monkeypatch.setenv("GITHUB_TOKEN", "dall-ambiente")
    env = credenziali.leggi_env("dalla-memoria")
    assert env["GITHUB_TOKEN"] == "dalla-memoria"


def test_leggi_env_senza_file_ne_ambiente(monkeypatch, tmp_path):
    monkeypatch.setattr(config, "ENV_PATHS", [str(tmp_path / "assente.env")])
    monkeypatch.delenv("GITHUB_TOKEN", raising=False)
    monkeypatch.delenv("GH_NOTIF_TOKEN", raising=False)
    env = credenziali.leggi_env()
    assert "GITHUB_TOKEN" not in env


def test_scrivi_token_nuovo_file_e_roundtrip(monkeypatch, tmp_path):
    percorso = tmp_path / "sotto" / ".env"
    scritto = credenziali.scrivi_token(TOKEN, path=percorso)
    assert scritto == str(percorso)
    assert percorso.read_text(encoding="utf-8") == "GITHUB_TOKEN=%s\n" % TOKEN
    assert not percorso.with_name(percorso.name + ".tmp").exists()
    monkeypatch.setattr(config, "ENV_PATHS", [str(percorso)])
    monkeypatch.delenv("GITHUB_TOKEN", raising=False)
    assert credenziali.leggi_env()["GITHUB_TOKEN"] == TOKEN


def test_scrivi_token_aggiorna_senza_duplicare(monkeypatch, tmp_path):
    percorso = tmp_path / ".env"
    percorso.write_text(
        "# commento\nGH_NOTIF_TOKEN=notif\nGITHUB_TOKEN=vecchio\n", encoding="utf-8")
    credenziali.scrivi_token(TOKEN_NUOVO, path=percorso)
    righe = percorso.read_text(encoding="utf-8").splitlines()
    assert righe.count("GITHUB_TOKEN=" + TOKEN_NUOVO) == 1
    assert "GITHUB_TOKEN=vecchio" not in righe
    assert "# commento" in righe
    assert "GH_NOTIF_TOKEN=notif" in righe


def test_scrivi_token_percorso_default(monkeypatch, tmp_path):
    destinazione = tmp_path / "predefinito" / ".env"
    monkeypatch.setattr(credenziali, "percorso_env", lambda: destinazione)
    scritto = credenziali.scrivi_token(TOKEN)
    assert scritto == str(destinazione)
    assert destinazione.exists()
    assert TOKEN in destinazione.read_text(encoding="utf-8")


def test_scrivi_token_permessi_posix(tmp_path):
    percorso = tmp_path / ".env"
    credenziali.scrivi_token(TOKEN, path=percorso)
    if os.name == "posix":
        assert stat.S_IMODE(percorso.stat().st_mode) == 0o600
