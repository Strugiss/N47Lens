# -*- coding: utf-8 -*-
"""Test del livello pubblico P0: configurazione TOML e CLI argparse."""

import os
import sys
from pathlib import Path

import pytest

QUI = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(os.path.dirname(QUI), "Script")
if SCRIPT not in sys.path:
    sys.path.insert(0, SCRIPT)

from n47lens import cli, config

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "n47lens.example.toml"


def test_example_config_is_valid_toml():
    data = config.load_config(str(EXAMPLE))
    assert data["github"]["owner"] == "your-github-username"
    assert data["pypi"]["package"] == "your-package"
    assert data["report"]["language"] == "en"


def test_load_config_rejects_broken_toml(tmp_path):
    path = tmp_path / "broken.toml"
    path.write_text("[github\nowner =", encoding="utf-8")
    with pytest.raises(ValueError):
        config.load_config(str(path))


def test_apply_config_updates_globals(tmp_path, monkeypatch):
    path = tmp_path / "n47lens.toml"
    path.write_text(
        '[github]\nowner = "acme"\nrepos = ["alpha", "beta"]\n'
        '[zenodo]\nrecords = [{ id = "123", label = "record" }]\n'
        '[pypi]\npackage = "acme-pkg"\n'
        '[openalex]\nmailto = "a@example.org"\norcid = "0000-0000-0000-0000"\n'
        '[report]\ntitle = "Acme Lens"\nlanguage = "en"\n',
        encoding="utf-8",
    )
    for name in (
        "OWNER", "REPOS", "OWNERS", "GITHUB_GROUPS", "ZENODO_RECORDS",
        "PYPI_PACKAGE", "PYPI_PACKAGES", "OPENALEX_MAILTO", "ORCID",
        "CASI_SOTTOMISSIONE", "TERMINI_MENZIONI", "ARCHIVE_QUERIES",
        "REPORT_TITLE", "REPORT_LANGUAGE",
    ):
        monkeypatch.setattr(config, name, getattr(config, name))

    config.apply_config(config.load_config(str(path)))

    assert config.OWNER == "acme"
    assert config.REPOS == ["alpha", "beta"]
    assert config.repo_full("alpha") == "acme/alpha"
    assert config.ZENODO_RECORDS == [("123", "record")]
    assert config.PYPI_PACKAGE == "acme-pkg"
    assert config.REPORT_TITLE == "Acme Lens"
    assert config.REPORT_LANGUAGE == "en"


def test_apply_config_rejects_bad_language(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "REPORT_LANGUAGE", config.REPORT_LANGUAGE)
    path = tmp_path / "n47lens.toml"
    path.write_text('[report]\nlanguage = "fr"\n', encoding="utf-8")
    with pytest.raises(ValueError):
        config.apply_config(config.load_config(str(path)))


def test_cli_help(capsys):
    with pytest.raises(SystemExit) as exc:
        cli.main(["--help"])
    assert exc.value.code == 0
    out = capsys.readouterr().out
    assert "--config" in out
    assert "--output" in out
    assert "--html" in out


def test_cli_version(capsys):
    with pytest.raises(SystemExit) as exc:
        cli.main(["--version"])
    assert exc.value.code == 0
    assert "n47lens 0.2.0" in capsys.readouterr().out


def test_cli_invalid_config_returns_2(tmp_path, capsys):
    path = tmp_path / "broken.toml"
    path.write_text("[github\nowner =", encoding="utf-8")
    assert cli.main(["--config", str(path)]) == 2
    assert "ERRORE" in capsys.readouterr().out
