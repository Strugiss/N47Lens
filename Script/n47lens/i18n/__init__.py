# -*- coding: utf-8 -*-
"""Cataloghi i18n di N47Lens (D-1: cataloghi Python).

`TESTI` e' il catalogo del report testuale (F1-F2), `HTML` quello del report
HTML (F3), uno per lingua in `i18n/it.py` e `i18n/en.py`. `t` legge `TESTI`;
`t_html` legge `HTML` e, per compatibilita', ricade su `TESTI` quando la
chiave non e' nel catalogo HTML. Fallback: lingua ignota -> italiano; chiave
assente -> chiave visibile. Nessuna dipendenza esterna.
"""

import html

from . import en, it

LINGUE = ("it", "en")
LINGUA_DEFAULT = "it"
CATALOGHI: dict[str, dict[str, str]] = {"it": it.TESTI, "en": en.TESTI}
CATALOGHI_HTML: dict[str, dict[str, str]] = {"it": it.HTML, "en": en.HTML}


def lingua_valida(lingua: str | None) -> str:
    """Codice lingua normalizzato: 'it'/'en'; assente o ignoto -> 'it'."""
    if lingua is None:
        return LINGUA_DEFAULT
    codice = str(lingua).strip().lower()
    return codice if codice in CATALOGHI else LINGUA_DEFAULT


def t(lingua: str | None, chiave: str, **kw: object) -> str:
    """Testo tradotto per `chiave`, con fallback italiano e poi chiave visibile."""
    codice = lingua_valida(lingua)
    testo = CATALOGHI[codice].get(chiave)
    if testo is None:
        testo = CATALOGHI[LINGUA_DEFAULT].get(chiave)
    if testo is None:
        return str(chiave)
    if not kw:
        return testo
    try:
        return testo % kw
    except (KeyError, TypeError, ValueError):
        return testo


def t_html(lingua: str | None, chiave: str, **kw: object) -> str:
    """Come `t`, ma sul catalogo HTML e con i parametri stringa escapati (F3).

    I template restano fidati (possono contenere markup); i valori dinamici
    passano da `html.escape(quote=True)`. Se la chiave non esiste nel catalogo
    HTML si ricade sul catalogo testuale (stessa lingua, poi italiano), così le
    chiavi condivise restano utilizzabili anche dal report HTML.
    """
    codice = lingua_valida(lingua)
    testo = CATALOGHI_HTML[codice].get(chiave)
    if testo is None:
        testo = CATALOGHI_HTML[LINGUA_DEFAULT].get(chiave)
    if testo is None:
        testo = CATALOGHI[codice].get(chiave)
    if testo is None:
        testo = CATALOGHI[LINGUA_DEFAULT].get(chiave)
    if testo is None:
        return str(chiave)
    if not kw:
        return testo
    escaped = {
        nome: html.escape(valore, quote=True) if isinstance(valore, str) else valore
        for nome, valore in kw.items()
    }
    try:
        return testo % escaped
    except (KeyError, TypeError, ValueError):
        return testo


def chiavi() -> set[str]:
    """Unione delle chiavi presenti nei cataloghi testuali italiano e inglese."""
    return set(CATALOGHI[LINGUA_DEFAULT]) | set(CATALOGHI["en"])


def chiavi_html() -> set[str]:
    """Unione delle chiavi presenti nei cataloghi HTML italiano e inglese."""
    return set(CATALOGHI_HTML[LINGUA_DEFAULT]) | set(CATALOGHI_HTML["en"])
