# -*- coding: utf-8 -*-
"""Test F5 (0.2.0): validazione e normalizzazione multi-owner/multi-package.

Matrice richiesta dal piano: forma singola (0.1.0) e multipla (0.2.0),
alternative in conflitto, duplicati, Zenodo, date ISO, tipi errati,
credenziali rifiutate, chiavi sconosciute come avviso e retrocompatibilita'
dei globali 0.1.0. Zero rete: solo dizionari e file TOML temporanei.
"""

import datetime
import os
import sys

import pytest

QUI = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(os.path.dirname(QUI), "Script")
if SCRIPT not in sys.path:
    sys.path.insert(0, SCRIPT)

from n47lens import config  # noqa: E402

ROOT = os.path.dirname(QUI)
GLOBALI = (
    "OWNER", "REPOS", "OWNERS", "GITHUB_GROUPS", "PYPI_PACKAGE", "PYPI_PACKAGES",
    "ZENODO_RECORDS", "OPENALEX_MAILTO", "ORCID", "CASI_SOTTOMISSIONE",
    "TERMINI_MENZIONI", "ARCHIVE_QUERIES", "REPORT_TITLE", "REPORT_LANGUAGE",
)
SEGRETO = "VALORE_SEGRETO_DI_PROVA"


def _isola(monkeypatch):
    for nome in GLOBALI:
        monkeypatch.setattr(config, nome, getattr(config, nome))


def _senza_errori(data):
    diagnostica = config.valida(data)
    assert diagnostica.errori == [], diagnostica.errori
    return diagnostica


def _con_errore(data, frammento):
    diagnostica = config.valida(data)
    assert diagnostica.errori, "nessun errore per %r" % (data,)
    assert any(frammento in errore for errore in diagnostica.errori), diagnostica.errori
    assert not diagnostica.ok
    return diagnostica


# ---------------------------------------------------------------- normalizza

def test_config_error_e_value_error():
    assert issubclass(config.ConfigError, ValueError)


def test_forma_singola_normalizzata():
    normale = config.normalizza(
        {"github": {"owner": "Acme", "repos": ["Alpha", "beta"]}})
    assert normale.origine == "singolo"
    assert [(g.owner, g.repos) for g in normale.owners] == [("Acme", ["Alpha", "beta"])]
    assert normale.repos == ["Acme/Alpha", "Acme/beta"]
    assert normale.packages == [config.PYPI_PACKAGE]


def test_forma_multipla_normalizzata():
    normale = config.normalizza({"github": {"owners": [
        {"owner": "Acme", "repos": ["alpha"]},
        {"owner": "Beta", "repos": ["gamma", "delta"]},
    ]}})
    assert normale.origine == "multiplo"
    assert [(g.owner, g.repos) for g in normale.owners] == [
        ("Acme", ["alpha"]),
        ("Beta", ["gamma", "delta"]),
    ]
    assert normale.repos == ["Acme/alpha", "Beta/gamma", "Beta/delta"]


def test_forma_default_normalizzata(monkeypatch):
    monkeypatch.setattr(config, "OWNER", "Fisso")
    monkeypatch.setattr(config, "REPOS", ["uno", "due"])
    monkeypatch.setattr(config, "PYPI_PACKAGE", "pkg-fisso")
    normale = config.normalizza({})
    assert normale.origine == "default"
    assert [(g.owner, g.repos) for g in normale.owners] == [("Fisso", ["uno", "due"])]
    assert normale.repos == ["Fisso/uno", "Fisso/due"]
    assert normale.packages == ["pkg-fisso"]


def test_package_e_packages_normalizzati():
    singolo = config.normalizza({"pypi": {"package": "solo"}})
    assert singolo.packages == ["solo"]
    multiplo = config.normalizza({"pypi": {"packages": ["alpha", "beta-pkg"]}})
    assert multiplo.packages == ["alpha", "beta-pkg"]


def test_gruppo_con_repos_vuota_ammesso():
    diagnostica = _senza_errori(
        {"github": {"owners": [{"owner": "a", "repos": []}]}})
    assert diagnostica.avvisi == []
    normale = config.normalizza({"github": {"owners": [{"owner": "a", "repos": []}]}})
    assert normale.owners[0].repos == []
    assert normale.repos == []


def test_packages_vuota_ammessa():
    diagnostica = _senza_errori({"pypi": {"packages": []}})
    assert diagnostica.avvisi == []
    normale = config.normalizza({"pypi": {"packages": []}})
    assert normale.packages == []
    assert normale.repos  # default github invariato


def test_apply_config_packages_vuota(tmp_path, monkeypatch):
    _isola(monkeypatch)
    path = tmp_path / "cfg.toml"
    path.write_text('[pypi]\npackages = []\n', encoding="utf-8")
    config.apply_config(config.load_config(str(path)))
    assert config.PYPI_PACKAGES == []
    assert config.PYPI_PACKAGE == ""


# ---------------------------------------------------------------- alternative

def test_entrambe_le_forme_github_rifiutate():
    _con_errore(
        {"github": {
            "owner": "a",
            "repos": ["r"],
            "owners": [{"owner": "b", "repos": ["s"]}],
        }},
        "alternativ",
    )


def test_entrambe_le_forme_pypi_rifiutate():
    _con_errore({"pypi": {"package": "a", "packages": ["b"]}}, "alternativ")


# ---------------------------------------------------------------- errori

CASI_ERRORE = [
    ({"github": {"owner": "   "}}, "owner"),
    ({"github": {"owner": "a", "repos": "abc"}}, "non una stringa"),
    ({"github": {"owner": "a", "repos": [1]}}, "stringa non vuota"),
    ({"github": {"owner": "a", "repos": ["  "]}}, "stringa non vuota"),
    ({"github": {"owners": "acme"}}, "lista di tabelle"),
    ({"github": {"owners": []}}, "vuota"),
    ({"github": {"owners": ["acme"]}}, "tabella"),
    ({"github": {"owners": [{"owner": "a"}]}}, "repos mancante"),
    ({"github": {"owners": [{"owner": "  ", "repos": ["r"]}]}}, "owner"),
    ({"github": {"owners": [
        {"owner": "Acme", "repos": ["a"]},
        {"owner": "acme", "repos": ["b"]},
    ]}}, "duplicato"),
    ({"github": {"owner": "a", "repos": ["Alpha", "alpha"]}}, "duplicato"),
    ({"pypi": {"package": "  "}}, "non vuota"),
    ({"pypi": {"packages": "abc"}}, "non una stringa"),
    ({"pypi": {"packages": ["my-pkg", "My.Pkg"]}}, "PEP 503"),
    ({"zenodo": {"records": "abc"}}, "lista di tabelle"),
    ({"zenodo": {"records": ["abc"]}}, "tabella"),
    ({"zenodo": {"records": [{"id": "abc"}]}}, "numerico"),
    ({"zenodo": {"records": [{"id": "1"}, {"id": 1}]}}, "duplicato"),
    ({"zenodo": {"records": [{"id": "1", "label": 5}]}}, "label"),
    ({"submissions": {"cases": [
        {"name": "JOSS", "org": "o", "repo": "r", "number": 1,
         "since": "07/08/2026"},
    ]}}, "ISO"),
    ({"submissions": {"cases": [
        {"name": "JOSS", "org": "o", "repo": "r", "number": 1,
         "since": "2026-02-30"},
    ]}}, "ISO"),
    ({"submissions": {"cases": [
        {"name": "JOSS", "org": "o", "repo": "r", "number": 0,
         "since": "2026-01-01"},
    ]}}, "intero positivo"),
    ({"submissions": {"cases": [
        {"name": "JOSS", "org": "o", "repo": "r", "number": -2,
         "since": "2026-01-01"},
    ]}}, "intero positivo"),
    ({"submissions": {"cases": [
        {"name": "JOSS", "org": "o", "repo": "r", "number": "3",
         "since": "2026-01-01"},
    ]}}, "intero positivo"),
    ({"submissions": {"cases": [
        {"name": "JOSS", "org": "o", "repo": "r", "number": True,
         "since": "2026-01-01"},
    ]}}, "intero positivo"),
    ({"submissions": {"cases": [{"name": "JOSS"}]}}, "mancante"),
    ({"mentions": {"terms": "abc"}}, "non una stringa"),
    ({"archive": {"queries": "abc"}}, "lista di tabelle"),
    ({"archive": {"queries": [{"label": "x"}]}}, "mancante"),
    ({"openalex": {"mailto": 5}}, "stringa"),
    ({"report": {"title": 5}}, "stringa"),
    ({"report": {"language": "fr"}}, "en"),
    ({"github": "acme"}, "tabella"),
]


@pytest.mark.parametrize("data,frammento", CASI_ERRORE)
def test_errori_bloccanti(data, frammento):
    _con_errore(data, frammento)


def test_radice_non_tabella():
    _con_errore([], "tabella")


def test_repo_duplicati_su_owner_diversi_ammessi():
    _senza_errori({"github": {"owners": [
        {"owner": "Acme", "repos": ["stesso"]},
        {"owner": "Beta", "repos": ["stesso"]},
    ]}})


def test_errori_multipli_raccolti_insieme():
    diagnostica = config.valida({
        "pypi": {"package": ""},
        "report": {"language": "fr"},
    })
    assert len(diagnostica.errori) >= 2


def test_since_data_toml_nativa_ammessa():
    _senza_errori({"submissions": {"cases": [
        {"name": "JOSS", "org": "openjournals", "repo": "joss-reviews",
         "number": 7, "since": datetime.date(2026, 1, 2)},
    ]}})


def test_zenodo_id_intero_ammesso():
    diagnostica = _senza_errori({"zenodo": {"records": [{"id": 123, "label": "r"}]}})
    assert diagnostica.avvisi == []


def test_id_duplicati_con_zeri_iniziali():
    _con_errore({"zenodo": {"records": [{"id": "00123"}, {"id": "123"}]}}, "duplicato")


# ---------------------------------------------------------------- credenziali

CASI_CREDENZIALI = [
    {"github": {"token": SEGRETO}},
    {"github": {"owners": [{"owner": "a", "repos": ["r"], "gh_token": SEGRETO}]}},
    {"zenodo": {"records": [{"id": "1", "auth": SEGRETO}]}},
    {"foo": {"bar": {"password": SEGRETO}}},
    {"mentions": {"terms": ["x"], "API_KEY": SEGRETO}},
    {"submissions": {"cases": [{"secret": SEGRETO}]}},
    {"github": {"github_token": SEGRETO, "gh_notif_token": SEGRETO}},
    {"pypi": {"apikey": SEGRETO}},
]


@pytest.mark.parametrize("data", CASI_CREDENZIALI)
def test_credenziali_rifiutate(data):
    diagnostica = _con_errore(data, "credenziale")
    for messaggio in diagnostica.errori + diagnostica.avvisi:
        assert SEGRETO not in messaggio


def test_credenziale_case_insensitive():
    _con_errore({"report": {"Token": SEGRETO}}, "credenziale")


# ---------------------------------------------------------------- avvisi

def test_chiavi_sconosciute_avvisi_non_errori():
    diagnostica = config.valida({
        "github": {"owner": "a", "repos": ["r"], "colore": "blu"},
        "sezione_ignota": {"x": 1},
    })
    assert diagnostica.errori == []
    assert diagnostica.ok
    assert any("github.colore" in a for a in diagnostica.avvisi)
    assert any("sezione_ignota" in a for a in diagnostica.avvisi)


def test_chiave_sconosciuta_in_owners_avviso():
    diagnostica = config.valida({"github": {"owners": [
        {"owner": "a", "repos": ["r"], "extra": 1},
    ]}})
    assert diagnostica.errori == []
    assert any("github.owners[0].extra" in a for a in diagnostica.avvisi)


def test_esempio_ufficiale_pulito():
    data = config.load_config(os.path.join(ROOT, "n47lens.example.toml"))
    diagnostica = config.valida(data)
    assert diagnostica.errori == []
    assert diagnostica.avvisi == []


# ---------------------------------------------------------------- apply_config

def test_apply_config_forma_multipla(tmp_path, monkeypatch):
    _isola(monkeypatch)
    path = tmp_path / "cfg.toml"
    path.write_text(
        '[[github.owners]]\nowner = "Acme"\nrepos = ["alpha"]\n'
        '[[github.owners]]\nowner = "Beta"\nrepos = ["gamma", "delta"]\n'
        '[pypi]\npackages = ["uno", "due"]\n',
        encoding="utf-8",
    )
    config.apply_config(config.load_config(str(path)))
    assert config.OWNER == "Acme"
    assert config.REPOS == ["alpha"]
    assert config.OWNERS == ["Acme", "Beta"]
    assert config.GITHUB_GROUPS == [
        {"owner": "Acme", "repos": ["alpha"]},
        {"owner": "Beta", "repos": ["gamma", "delta"]},
    ]
    assert config.PYPI_PACKAGE == "uno"
    assert config.PYPI_PACKAGES == ["uno", "due"]


def test_apply_config_retrocompatibile_010(tmp_path, monkeypatch):
    _isola(monkeypatch)
    path = tmp_path / "cfg.toml"
    path.write_text(
        '[github]\nowner = "acme"\nrepos = ["alpha", "beta"]\n'
        '[zenodo]\nrecords = [{ id = "123", label = "record" }]\n'
        '[pypi]\npackage = "acme-pkg"\n'
        '[openalex]\nmailto = "a@example.org"\norcid = "0000-0000-0000-0000"\n'
        '[report]\ntitle = "Acme Lens"\nlanguage = "en"\n',
        encoding="utf-8",
    )
    config.apply_config(config.load_config(str(path)))
    assert config.OWNER == "acme"
    assert config.REPOS == ["alpha", "beta"]
    assert config.repo_full("alpha") == "acme/alpha"
    assert config.OWNERS == ["acme"]
    assert config.GITHUB_GROUPS == [{"owner": "acme", "repos": ["alpha", "beta"]}]
    assert config.ZENODO_RECORDS == [("123", "record")]
    assert config.PYPI_PACKAGE == "acme-pkg"
    assert config.PYPI_PACKAGES == ["acme-pkg"]
    assert config.REPORT_TITLE == "Acme Lens"
    assert config.REPORT_LANGUAGE == "en"


def test_apply_config_senza_report_mantiene_default_en(tmp_path, monkeypatch):
    _isola(monkeypatch)
    path = tmp_path / "cfg.toml"
    path.write_text('[pypi]\npackage = "acme-pkg"\n', encoding="utf-8")
    config.apply_config(config.load_config(str(path)))
    assert config.REPORT_LANGUAGE == "en"


def test_apply_config_report_senza_language_mantiene_default_en(tmp_path, monkeypatch):
    _isola(monkeypatch)
    path = tmp_path / "cfg.toml"
    path.write_text('[report]\ntitle = "Acme Lens"\n', encoding="utf-8")
    config.apply_config(config.load_config(str(path)))
    assert config.REPORT_LANGUAGE == "en"


def test_apply_config_senza_github_non_tocca_owner(tmp_path, monkeypatch):
    _isola(monkeypatch)
    monkeypatch.setattr(config, "OWNER", "Fisso")
    monkeypatch.setattr(config, "REPOS", ["uno"])
    monkeypatch.setattr(config, "PYPI_PACKAGE", "vecchio")
    path = tmp_path / "cfg.toml"
    path.write_text('[pypi]\npackage = "nuovo"\n', encoding="utf-8")
    config.apply_config(config.load_config(str(path)))
    assert config.OWNER == "Fisso"
    assert config.REPOS == ["uno"]
    assert config.OWNERS == ["Fisso"]
    assert config.GITHUB_GROUPS == [{"owner": "Fisso", "repos": ["uno"]}]
    assert config.PYPI_PACKAGE == "nuovo"
    assert config.PYPI_PACKAGES == ["nuovo"]


def test_apply_config_invalida_non_tocca_i_globali(tmp_path, monkeypatch):
    _isola(monkeypatch)
    monkeypatch.setattr(config, "OWNER", "Prima")
    path = tmp_path / "cfg.toml"
    path.write_text(
        '[github]\nowner = "x"\ntoken = "%s"\n' % SEGRETO,
        encoding="utf-8",
    )
    with pytest.raises(config.ConfigError) as exc:
        config.apply_config(config.load_config(str(path)))
    assert "credenziale" in str(exc.value)
    assert SEGRETO not in str(exc.value)
    assert config.OWNER == "Prima"


def test_apply_config_since_data_toml(tmp_path, monkeypatch):
    _isola(monkeypatch)
    path = tmp_path / "cfg.toml"
    path.write_text(
        '[submissions]\n'
        'cases = [{ name = "JOSS", org = "o", repo = "r", number = 3, '
        'since = 2026-01-02 }]\n',
        encoding="utf-8",
    )
    config.apply_config(config.load_config(str(path)))
    assert config.CASI_SOTTOMISSIONE == [("JOSS", "o", "r", 3, "2026-01-02")]


def test_apply_config_zenodo_id_intero(tmp_path, monkeypatch):
    _isola(monkeypatch)
    path = tmp_path / "cfg.toml"
    path.write_text(
        '[zenodo]\nrecords = [{ id = 123, label = "record" }]\n',
        encoding="utf-8",
    )
    config.apply_config(config.load_config(str(path)))
    assert config.ZENODO_RECORDS == [("123", "record")]
