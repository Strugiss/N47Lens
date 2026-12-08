# -*- coding: utf-8 -*-
"""Runner unico CLI/GUI: raccolta + render testo/HTML, senza stampa e senza file.

La CLI usa `esegui` e scrive i risultati; la GUI usera' lo stesso `esegui` con
un client reale e mostrera' testo/HTML in memoria. `on_step` riceve i nomi delle
sezioni (A-K) per l'avanzamento nella GUI.
"""

from dataclasses import dataclass

from . import report, report_html


@dataclass
class RisultatoRun:
    """Esito di un run: dati raccolti, testo e HTML gia' renderizzati."""

    data: report.ReportData
    testo: str
    html: str | None = None
    html_errore: str | None = None


def _step(on_step, nome):
    if on_step is not None:
        on_step(nome)


def esegui(env, client, lingua=None, on_step=None, path=None, report_path=None):
    """Raccoglie e renderizza in memoria; nessuna stampa e nessun file scritto.

    `path` e' il percorso HTML (il footer ne deriva il .txt); la GUI lo lascia
    a None.
    """
    from . import cli

    data = cli.raccogli(env, client, on_step=on_step)
    _step(on_step, "F")
    buffer = report.MemoryWriter(report_path or "")
    report.render(data, buffer, lingua=lingua)
    html = None
    html_errore = None
    try:
        html = report_html.costruisci_html(data, path=path, lingua=lingua)
    except Exception as exc:  # l'HTML non deve far fallire il run testuale
        html_errore = "%s: %s" % (type(exc).__name__, exc)
    return RisultatoRun(data=data, testo=buffer.testo(), html=html,
                        html_errore=html_errore)
