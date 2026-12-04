# -*- coding: utf-8 -*-
"""Test unitari di n47lens.config: repo_full e struttura delle costanti.

Verifica presenza e forma delle costanti chiave (REPOS, ZENODO_RECORDS,
CASI_SOTTOMISSIONE, TERMINI_MENZIONI, tuning, path); nessun accesso a file,
nessuna rete, nessuna credenziale.
Eseguibile con `python -m pytest Test\\test_config.py -q` o `python test_config.py`.
"""

import os
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(os.path.dirname(QUI), "Script")
if SCRIPT not in sys.path:
    sys.path.insert(0, SCRIPT)

from n47lens import config


def test_repo_full():
    assert config.repo_full("N47Lab") == "Strugiss/N47Lab"
    assert config.repo_full("research-timeline") == "Strugiss/research-timeline"
    assert config.repo_full("") == "Strugiss/"


def test_repos():
    assert isinstance(config.REPOS, list)
    assert len(config.REPOS) == 6
    assert all(isinstance(r, str) and r for r in config.REPOS)
    assert len(set(config.REPOS)) == len(config.REPOS)


def test_zenodo_records():
    assert isinstance(config.ZENODO_RECORDS, list)
    assert len(config.ZENODO_RECORDS) == 8
    for voce in config.ZENODO_RECORDS:
        assert isinstance(voce, (tuple, list)) and len(voce) == 2, repr(voce)
        record_id, nome = voce
        assert isinstance(record_id, str) and record_id.isdigit(), repr(voce)
        assert isinstance(nome, str) and nome.strip(), repr(voce)


def test_casi_sottomissione():
    assert isinstance(config.CASI_SOTTOMISSIONE, list)
    assert len(config.CASI_SOTTOMISSIONE) == 2
    for caso in config.CASI_SOTTOMISSIONE:
        assert isinstance(caso, (tuple, list)) and len(caso) == 5, repr(caso)
        nome, owner, repo, numero, data = caso
        assert isinstance(nome, str) and nome.strip(), repr(caso)
        assert isinstance(owner, str) and owner.strip(), repr(caso)
        assert isinstance(repo, str) and repo.strip(), repr(caso)
        assert isinstance(numero, int) and numero > 0, repr(caso)
        assert isinstance(data, str) and len(data) == 10 and data[4] == "-", repr(caso)


def test_termini_menzioni():
    assert isinstance(config.TERMINI_MENZIONI, list)
    assert len(config.TERMINI_MENZIONI) > 0
    assert all(isinstance(t, str) and t.strip() for t in config.TERMINI_MENZIONI)


def test_tuning():
    assert isinstance(config.SLEEP, (int, float)) and config.SLEEP >= 0
    assert isinstance(config.BACKOFF_SEC, (int, float)) and config.BACKOFF_SEC > 0
    assert isinstance(config.TIMEOUT_SEC, (int, float)) and config.TIMEOUT_SEC > 0
    assert isinstance(config.RETRY_PYPI_SEC, (int, float)) and config.RETRY_PYPI_SEC > 0
    assert isinstance(config.MAX_LOG, int) and config.MAX_LOG > 0
    assert isinstance(config.MAX_ISSUE_CAMPIONE, int) and config.MAX_ISSUE_CAMPIONE > 0


def test_path_stringhe():
    for nome in ("ENV_PATH", "REPORT_PATH"):
        valore = getattr(config, nome)
        assert isinstance(valore, str), nome
        assert valore.strip(), nome
        assert os.path.isabs(valore), nome
    assert os.path.basename(config.REPORT_PATH), "REPORT_PATH senza nome file"


def test_identita_e_url():
    for nome in ("GITHUB_API", "ZENODO_API", "PYPI_API", "PYPISTATS_API", "OPENALEX_API"):
        assert getattr(config, nome).startswith("https://"), nome
    assert config.OWNER == "Strugiss"
    assert config.PYPI_PACKAGE == "research-timeline"
    assert isinstance(config.OPENALEX_MAILTO, str) and "@" in config.OPENALEX_MAILTO
    assert isinstance(config.ORCID, str) and config.ORCID.count("-") == 3


def main():
    test = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    for t in test:
        t()
    print("PASS: %d/%d test config" % (len(test), len(test)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
