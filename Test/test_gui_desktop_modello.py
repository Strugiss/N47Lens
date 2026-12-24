# -*- coding: utf-8 -*-
"""Test F3 (0.3.0): modello del form della GUI desktop (zero Tk, zero rete).

Coprono parse di repository e Zenodo, errori di validazione in italiano,
`a_dict` completo e autosufficiente, il test anti-eredita' (dopo
`apply_config` nessun default del laboratorio), il round-trip conservativo
con `base` (incluse forma `packages` e `owners` a un gruppo), il rifiuto
multi-owner/multi-package, il rifiuto di credenziali nel TOML, `da_dict`,
`toml_da_form`, `FASI`. ZERO rete: solo dizionari e file `tmp_path`.
"""

import dataclasses
import os
import sys
import tomllib
from pathlib import Path

import pytest

QUI = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(os.path.dirname(QUI), "Script")
if SCRIPT not in sys.path:
    sys.path.insert(0, SCRIPT)

from n47lens import config  # noqa: E402
from n47lens.gui_desktop import modello  # noqa: E402

SEGRETO = "VALORE_SEGRETO_DI_PROVA"
GLOBALI = (
    "OWNER", "REPOS", "OWNERS", "GITHUB_GROUPS", "PYPI_PACKAGE", "PYPI_PACKAGES",
    "ZENODO_RECORDS", "OPENALEX_MAILTO", "ORCID", "CASI_SOTTOMISSIONE",
    "TERMINI_MENZIONI", "ARCHIVE_QUERIES", "REPORT_TITLE", "REPORT_LANGUAGE",
)


def _isola(monkeypatch):
    for nome in GLOBALI:
        monkeypatch.setattr(config, nome, getattr(config, nome))


# ---------------------------------------------------------------- parse

def test_parse_repos():
    assert modello.parse_repos(" uno \n\n  due  \n") == ["uno", "due"]
    assert modello.parse_repos("") == []
    assert modello.parse_repos(None) == []


def test_parse_zenodo():
    assert modello.parse_zenodo("123\n\n 456 | etichetta | extra \n") == [
        ("123", ""), ("456", "etichetta | extra")]
    assert modello.parse_zenodo(None) == []


# ---------------------------------------------------------------- a_dict

def test_a_dict_minimale_completo():
    form = modello.FormConfig(owner="mario", repos=["progetto"])
    assert form.a_dict() == {
        "report": {"title": "N47Lens", "language": "it"},
        "github": {"owner": "mario", "repos": ["progetto"]},
        "zenodo": {"records": []},
        "pypi": {"packages": []},
        "openalex": {"mailto": "", "orcid": ""},
        "submissions": {"cases": []},
        "mentions": {"terms": []},
        "archive": {"queries": []},
    }


def test_a_dict_con_zenodo_e_pypi():
    form = modello.FormConfig(
        owner="mario", repos=["progetto"],
        zenodo_records=[("123456", "release 1.0")],
        pypi_package="mio-pkg", lingua="en")
    data = form.a_dict()
    assert data["zenodo"] == {"records": [{"id": "123456", "label": "release 1.0"}]}
    assert data["pypi"] == {"package": "mio-pkg"}
    assert data["report"]["language"] == "en"
    assert config.valida(data).errori == []


def test_config_minima_non_eredita_default_lab(monkeypatch):
    _isola(monkeypatch)
    data = modello.FormConfig(owner="mario", repos=["progetto"]).a_dict()
    assert config.valida(data).errori == []
    config.apply_config(data)
    assert config.OWNER == "mario"
    assert config.REPOS == ["progetto"]
    assert config.OWNERS == ["mario"]
    assert config.GITHUB_GROUPS == [{"owner": "mario", "repos": ["progetto"]}]
    assert config.ZENODO_RECORDS == []
    assert config.PYPI_PACKAGES == []
    assert config.PYPI_PACKAGE == ""
    assert config.TERMINI_MENZIONI == []
    assert config.ARCHIVE_QUERIES == []
    assert config.CASI_SOTTOMISSIONE == []
    assert config.ORCID == ""
    assert config.OPENALEX_MAILTO == ""
    assert config.REPORT_LANGUAGE == "it"


def test_roundtrip_conserva_sezioni_avanzate():
    base = {
        "report": {"title": "Acme Lens", "language": "en", "output": "acme.txt"},
        "github": {"owner": "vecchio", "repos": ["r1"]},
        "zenodo": {"records": [{"id": "1", "label": "uno"}]},
        "pypi": {"package": "vecchio-pkg"},
        "openalex": {"mailto": "a@example.org", "orcid": "0000-0000-0000-0000"},
        "submissions": {"cases": [{
            "name": "JOSS", "org": "openjournals", "repo": "joss-reviews",
            "number": 7, "since": "2026-01-01"}]},
        "mentions": {"terms": ["vecchio"]},
        "archive": {"queries": [{"label": "q", "query": '"x"'}]},
    }
    form = modello.FormConfig(
        owner="mario", repos=["progetto"], zenodo_records=[("123", "r")],
        pypi_package="mio-pkg", lingua="it")
    data = form.a_dict(base)
    assert data["report"] == {"title": "Acme Lens", "language": "it",
                              "output": "acme.txt"}
    assert data["openalex"] == base["openalex"]
    assert data["submissions"] == base["submissions"]
    assert data["mentions"] == base["mentions"]
    assert data["archive"] == base["archive"]
    assert data["github"] == {"owner": "mario", "repos": ["progetto"]}
    assert data["zenodo"] == {"records": [{"id": "123", "label": "r"}]}
    assert data["pypi"] == {"package": "mio-pkg"}
    assert config.valida(data).errori == []
    # `base` non viene mutata
    assert base["github"] == {"owner": "vecchio", "repos": ["r1"]}
    assert base["report"]["language"] == "en"


def test_base_senza_title_usa_default_n47lens():
    base = {"report": {"language": "en"}}
    data = modello.FormConfig(owner="mario", repos=["p"]).a_dict(base)
    assert data["report"] == {"title": "N47Lens", "language": "it"}


def test_base_packages_conserva_forma():
    base = {"pypi": {"packages": ["uno"]}}
    form = modello.FormConfig(owner="mario", repos=["p"], pypi_package="due")
    assert form.a_dict(base)["pypi"] == {"packages": ["due"]}
    vuoto = modello.FormConfig(owner="mario", repos=["p"], pypi_package="")
    assert vuoto.a_dict(base)["pypi"] == {"packages": []}
    assert vuoto.a_dict({"pypi": {"package": "uno"}})["pypi"] == {"packages": []}


def test_base_owners_un_gruppo_aggiornato():
    base = {"github": {"owners": [{"owner": "vecchio", "repos": ["r"]}]}}
    data = modello.FormConfig(owner="mario", repos=["p"]).a_dict(base)
    assert data["github"] == {"owners": [{"owner": "mario", "repos": ["p"]}]}
    assert "owner" not in data["github"]
    assert "repos" not in data["github"]


def test_a_dict_senza_token():
    campi = {f.name for f in dataclasses.fields(modello.FormConfig)}
    assert campi == {"owner", "repos", "zenodo_records", "pypi_package", "lingua"}
    testo = modello.toml_da_form(modello.FormConfig(owner="mario", repos=["p"]))
    assert "token" not in testo.lower()


# ---------------------------------------------------------------- errori

def test_errori_form_vuoto():
    errori = modello.FormConfig().errori()
    assert any("Proprietario GitHub mancante" in e for e in errori)
    assert any("almeno un repository" in e for e in errori)


def test_errori_repos_con_slash_e_duplicati():
    form = modello.FormConfig(owner="mario", repos=["a/b", "doppio", "Doppio", "ok"])
    errori = form.errori()
    assert any('non deve contenere "/"' in e for e in errori)
    assert any("duplicato" in e.lower() for e in errori)


def test_errori_zenodo_non_numerico_e_duplicato():
    form = modello.FormConfig(
        owner="mario", repos=["ok"],
        zenodo_records=[("abc", ""), ("001", ""), ("1", "")])
    errori = form.errori()
    assert any("numerico" in e for e in errori)
    assert any("duplicato" in e.lower() for e in errori)


def test_errori_lingua_non_valida():
    form = modello.FormConfig(owner="mario", repos=["ok"], lingua="de")
    assert any("Lingua" in e for e in form.errori())
    assert modello.FormConfig(owner="mario", repos=["ok"]).errori() == []
    assert modello.FormConfig(owner="mario", repos=["ok"], lingua="en").errori() == []


# ---------------------------------------------------------------- da_dict

def test_da_dict_forma_singola():
    form = modello.FormConfig.da_dict({
        "github": {"owner": "mario", "repos": ["uno", "due"]},
        "zenodo": {"records": [{"id": "123", "label": "rec"}]},
        "pypi": {"package": "pkg"},
        "report": {"language": "en"},
    })
    assert form == modello.FormConfig(
        owner="mario", repos=["uno", "due"], zenodo_records=[("123", "rec")],
        pypi_package="pkg", lingua="en")


def test_da_dict_primo_gruppo_e_primo_pacchetto():
    form = modello.FormConfig.da_dict({
        "github": {"owners": [
            {"owner": "primo", "repos": ["a"]},
            {"owner": "secondo", "repos": ["b"]},
        ]},
        "pypi": {"packages": ["p1", "p2"]},
    })
    assert form.owner == "primo"
    assert form.repos == ["a"]
    assert form.pypi_package == "p1"
    assert form.lingua == "it"


def test_da_dict_vuoto():
    assert modello.FormConfig.da_dict({}) == modello.FormConfig()


# ---------------------------------------------------------------- rappresentabile

def test_rappresentabile():
    assert modello.rappresentabile({"github": {"owner": "a", "repos": ["r"]}})[0] is True
    assert modello.rappresentabile(
        {"github": {"owners": [{"owner": "a", "repos": ["r"]}]}})[0] is True
    assert modello.rappresentabile({"pypi": {"packages": ["a"]}})[0] is True
    ok, motivo = modello.rappresentabile({"github": {"owners": [
        {"owner": "a", "repos": ["r"]}, {"owner": "b", "repos": ["s"]}]}})
    assert ok is False and "multi-proprietario" in motivo
    ok2, motivo2 = modello.rappresentabile({"pypi": {"packages": ["a", "b"]}})
    assert ok2 is False and "multi-pacchetto" in motivo2


# ---------------------------------------------------------------- apri_file

def test_apri_file_valido(tmp_path):
    path = tmp_path / "ok.toml"
    path.write_text('[github]\nowner = "mario"\nrepos = ["p"]\n', encoding="utf-8")
    data = modello.apri_file(path)
    assert data["github"]["owner"] == "mario"


def test_apri_file_non_valido(tmp_path):
    path = tmp_path / "cattivo.toml"
    path.write_text('[github]\nowner = ""\nrepos = ["p"]\n', encoding="utf-8")
    with pytest.raises(config.ConfigError) as exc:
        modello.apri_file(path)
    assert "owner" in str(exc.value)


def test_apri_file_rotto_e_assente(tmp_path):
    rotto = tmp_path / "rotto.toml"
    rotto.write_text("[github\nowner =", encoding="utf-8")
    with pytest.raises(config.ConfigError):
        modello.apri_file(rotto)
    with pytest.raises(config.ConfigError):
        modello.apri_file(tmp_path / "assente.toml")


def test_apri_file_rifiuta_credenziali(tmp_path):
    path = tmp_path / "token.toml"
    path.write_text(
        '[github]\nowner = "mario"\nrepos = ["p"]\ntoken = "%s"\n' % SEGRETO,
        encoding="utf-8")
    with pytest.raises(config.ConfigError) as exc:
        modello.apri_file(path)
    assert "credenziale" in str(exc.value)
    assert SEGRETO not in str(exc.value)


# ---------------------------------------------------------------- toml_da_form

def test_toml_da_form_roundtrip_valido():
    form = modello.FormConfig(
        owner="mario", repos=["progetto"],
        zenodo_records=[("123456", "release 1.0")],
        pypi_package="mio-pkg", lingua="it")
    testo = modello.toml_da_form(form)
    data = tomllib.loads(testo)
    assert data["github"] == {"owner": "mario", "repos": ["progetto"]}
    assert data["pypi"] == {"package": "mio-pkg"}
    assert data["report"] == {"title": "N47Lens", "language": "it"}
    assert config.valida(data).errori == []
    base = {"report": {"output": "out.txt"}, "mentions": {"terms": ["x"]}}
    data2 = tomllib.loads(modello.toml_da_form(form, base))
    assert data2["report"]["output"] == "out.txt"
    assert data2["mentions"] == {"terms": ["x"]}
    assert config.valida(data2).errori == []


# ---------------------------------------------------------------- contorno

def test_fasi_etichette_e_totale():
    assert modello.TOTALE_FASI == 11
    assert len(modello.FASI) == 11
    assert set(modello.FASI) == set("ABCDEFGHIJK")
    assert list(modello.FASI)[-1] == "F"
    assert modello.FASI["D"] == "CI/Actions"
    assert modello.FASI["A"] == "Repository GitHub"


def test_percorso_config():
    assert modello.percorso_config() == (
        Path.home() / ".config" / "n47lens" / "n47lens.toml")


def test_scrivi_atomico(tmp_path):
    path = tmp_path / "sub" / "x.toml"
    modello.scrivi_atomico(path, "a = 1\n")
    assert path.read_text(encoding="utf-8") == "a = 1\n"
    assert not path.with_name("x.toml.tmp").exists()
