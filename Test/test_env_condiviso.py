# -*- coding: utf-8 -*-
"""Test della lettura del token condiviso: KEY=VALUE, token nudo e fallback.

Nessun token reale: solo valori fittizi in file temporanei.
"""
import os
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(os.path.dirname(QUI), "Script")
if SCRIPT not in sys.path:
    sys.path.insert(0, SCRIPT)

from n47lens.core import parse_env_any  # noqa: E402


def test_key_value(tmp_path):
    p = tmp_path / "keys.env"
    p.write_text("GITHUB_TOKEN=abc\nGH_NOTIF_TOKEN=def\n", encoding="utf-8")
    env, path, err = parse_env_any([str(p)])
    assert err is None and path == str(p)
    assert env == {"GITHUB_TOKEN": "abc", "GH_NOTIF_TOKEN": "def"}


def test_token_nudo(tmp_path):
    p = tmp_path / "token.env"
    p.write_text("ghp_test_token\n", encoding="utf-8")
    env, path, err = parse_env_any([str(p)])
    assert err is None and path == str(p)
    assert env["GITHUB_TOKEN"] == "ghp_test_token"
    assert env["GH_NOTIF_TOKEN"] == "ghp_test_token"


def test_fallback_al_secondo_file(tmp_path):
    buono = tmp_path / "buono.env"
    buono.write_text("GITHUB_TOKEN=abc\n", encoding="utf-8")
    env, path, err = parse_env_any(
        [str(tmp_path / "assente.env"), str(buono)])
    assert err is None and path == str(buono)
    assert env["GITHUB_TOKEN"] == "abc"


def test_nessun_file(tmp_path):
    env, path, err = parse_env_any([str(tmp_path / "assente.env")])
    assert env == {} and path is None and err
