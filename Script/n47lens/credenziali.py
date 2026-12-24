# -*- coding: utf-8 -*-
"""Percorsi e token condivisi tra GUI web e GUI desktop (D26).

Unico punto per il file `.env` e per `GITHUB_TOKEN`: il percorso standard e'
`~/.config/n47lens/.env` (atomico, 0600 su POSIX). Lettura con precedenza
file -> ambiente -> token in memoria. Nessuna stampa, nessun log di token.
"""

import os
import sys
from pathlib import Path

from . import config, core


def percorso_env() -> Path:
    """Percorso standard del file `.env` dell'utente."""
    return Path.home() / ".config" / "n47lens" / ".env"


def percorsi_lettura() -> list[str]:
    """Percorsi letti: `.env` accanto all'eseguibile se frozen, poi `config.ENV_PATHS`."""
    percorsi: list[str] = []
    if getattr(sys, "frozen", False):
        percorsi.append(str(Path(sys.executable).resolve().parent / ".env"))
    percorsi.extend(str(percorso) for percorso in config.ENV_PATHS)
    return percorsi


def leggi_env(token_memoria=None) -> dict:
    """Legge `GITHUB_TOKEN`/`GH_NOTIF_TOKEN`: file -> ambiente -> token in memoria."""
    env, _path, _errore = core.parse_env_any(percorsi_lettura())
    env = dict(env)
    for chiave in ("GITHUB_TOKEN", "GH_NOTIF_TOKEN"):
        if os.environ.get(chiave):
            env[chiave] = os.environ[chiave]
    if token_memoria:
        env["GITHUB_TOKEN"] = str(token_memoria)
    return env


def _chmod_600(percorso: Path) -> None:
    """Permessi stretti su POSIX; su Windows `chmod` non ha effetto reale."""
    try:
        os.chmod(percorso, 0o600)
    except OSError:
        pass


def scrivi_token(token, path=None) -> str:
    """Aggiorna o aggiunge `GITHUB_TOKEN=` nel `.env` (atomico, 0600 su POSIX).

    Restituisce il percorso scritto. Il valore del token non viene mai
    restituito nei messaggi: chi chiama mostra solo il percorso.
    """
    percorso = Path(path) if path is not None else percorso_env()
    percorso.parent.mkdir(parents=True, exist_ok=True)
    righe: list[str] = []
    if percorso.exists():
        righe = percorso.read_text(encoding="utf-8").splitlines()
    trovate = False
    for indice, riga in enumerate(righe):
        if riga.strip().startswith("GITHUB_TOKEN="):
            righe[indice] = "GITHUB_TOKEN=" + str(token)
            trovate = True
    if not trovate:
        righe.append("GITHUB_TOKEN=" + str(token))
    temporaneo = percorso.with_name(percorso.name + ".tmp")
    temporaneo.write_text("\n".join(righe) + "\n", encoding="utf-8")
    _chmod_600(temporaneo)
    os.replace(temporaneo, percorso)
    _chmod_600(percorso)
    return str(percorso)
