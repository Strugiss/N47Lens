# -*- coding: utf-8 -*-
"""Serializzatore TOML minimale in sola stdlib (D23).

`dumps(data)` produce TOML leggibile da `tomllib`: tabelle `[sezione]` per i
dict di primo livello (e sottotabelle annidate), tabelle inline
`{ chiave = valore }` dentro le liste, stringhe basic con escape. I tipi
data/ora diventano stringhe ISO (semanticamente equivalenti per i validatori).
Nessuna dipendenza esterna.
"""

import datetime
import math
import re

_CHIAVE_SEMPLICE = re.compile(r"^[A-Za-z0-9_-]+$")


def _chiave(nome: str) -> str:
    """Chiave nuda se ammessa da TOML, altrimenti basic string quotata."""
    if _CHIAVE_SEMPLICE.match(nome):
        return nome
    return _stringa(nome)


def _stringa(valore: str) -> str:
    pezzi = ['"']
    for carattere in valore:
        codice = ord(carattere)
        if carattere == '"':
            pezzi.append('\\"')
        elif carattere == "\\":
            pezzi.append("\\\\")
        elif carattere == "\n":
            pezzi.append("\\n")
        elif carattere == "\t":
            pezzi.append("\\t")
        elif carattere == "\r":
            pezzi.append("\\r")
        elif carattere == "\b":
            pezzi.append("\\b")
        elif carattere == "\f":
            pezzi.append("\\f")
        elif codice < 0x20 or codice == 0x7F:
            pezzi.append("\\u%04x" % codice)
        else:
            pezzi.append(carattere)
    pezzi.append('"')
    return "".join(pezzi)


def _valore(valore: object) -> str:
    if isinstance(valore, bool):
        return "true" if valore else "false"
    if isinstance(valore, int):
        return str(valore)
    if isinstance(valore, float):
        if math.isnan(valore):
            return "nan"
        if math.isinf(valore):
            return "inf" if valore > 0 else "-inf"
        return repr(valore)
    if isinstance(valore, str):
        return _stringa(valore)
    if isinstance(valore, (datetime.datetime, datetime.date, datetime.time)):
        return _stringa(valore.isoformat())
    if isinstance(valore, (list, tuple)):
        return "[" + ", ".join(_valore(elemento) for elemento in valore) + "]"
    if isinstance(valore, dict):
        if not valore:
            return "{}"
        return "{ " + ", ".join(
            "%s = %s" % (_chiave(str(chiave)), _valore(v))
            for chiave, v in valore.items()) + " }"
    raise TypeError("tipo non supportato per TOML: %s" % type(valore).__name__)


def _scrivi_tabella(righe: list[str], percorso: list[str], tabella: dict,
                    radice: bool = False) -> None:
    semplici = [(chiave, valore) for chiave, valore in tabella.items()
                if not isinstance(valore, dict)]
    sotto = [(chiave, valore) for chiave, valore in tabella.items()
             if isinstance(valore, dict)]
    if not radice:
        if righe and righe[-1] != "":
            righe.append("")
        if percorso:
            righe.append("[%s]" % ".".join(_chiave(nome) for nome in percorso))
    for chiave, valore in semplici:
        righe.append("%s = %s" % (_chiave(chiave), _valore(valore)))
    for chiave, valore in sotto:
        _scrivi_tabella(righe, percorso + [chiave], valore)


def dumps(data: dict) -> str:
    """Serializza un dict in TOML, con newline finale.

    Solleva TypeError se la radice non e' un dict, se una chiave non e'
    una stringa o se un valore ha un tipo non rappresentabile in TOML.
    """
    if not isinstance(data, dict):
        raise TypeError("dumps richiede un dict alla radice")
    for chiave in data:
        if not isinstance(chiave, str):
            raise TypeError("chiave TOML non stringa: %r" % (chiave,))
    righe: list[str] = []
    _scrivi_tabella(righe, [], data, radice=True)
    return "\n".join(righe).rstrip("\n") + "\n"
