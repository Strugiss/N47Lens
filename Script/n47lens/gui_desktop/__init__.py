# -*- coding: utf-8 -*-
"""GUI desktop di N47Lens (F5, 0.3.0): finestra tkinter/ttk in italiano.

Il package e' diviso in tre strati: `modello` (form <-> dict TOML, senza
Tk), `motore` (thread worker + coda eventi, senza Tk) e `finestra` (Tk/ttk).
L'import di tkinter avviene solo in `avvia` (import ritardato): `--version`
e `--help` funzionano anche senza display.
"""

import argparse
import sys

from .. import __version__, config
from .modello import FormConfig


def build_parser() -> argparse.ArgumentParser:
    """Parser di `n47lens desktop` (e di `python -m n47lens.gui_desktop`)."""
    parser = argparse.ArgumentParser(
        prog="n47lens desktop",
        description="GUI desktop di N47Lens (finestra tkinter/ttk).",
    )
    parser.add_argument("--config", metavar="PATH",
                        help="file TOML da caricare all'avvio")
    parser.add_argument("--version", action="version",
                        version="n47lens desktop %s" % __version__)
    return parser


def _carica_avvio(args) -> tuple[FormConfig | None, dict | None, str]:
    """Ritorna (form, base, avviso) leggendo `--config` o la config automatica (A-7)."""
    from . import modello

    percorso = args.config
    if not percorso:
        automatica = modello.percorso_config()
        if automatica.exists():
            percorso = str(automatica)
    if not percorso:
        return None, None, ""
    try:
        data = modello.apri_file(percorso)
    except (config.ConfigError, OSError) as exc:
        return None, None, "Configurazione non caricata (%s): %s" % (percorso, exc)
    ok, motivo = modello.rappresentabile(data)
    if not ok:
        return None, None, motivo
    return modello.FormConfig.da_dict(data), data, ""


def avvia(argv=None) -> int:
    """Avvia la finestra desktop; ritorna 0, oppure 2 se Tk/display non e' disponibile."""
    parser = build_parser()
    args = parser.parse_args(list(sys.argv[1:] if argv is None else argv))
    try:
        import tkinter
    except ImportError:
        print("ERRORE: tkinter non è disponibile in questa installazione di Python.",
              file=sys.stderr)
        return 2
    try:
        from . import finestra
    except ImportError as exc:
        print("ERRORE: tkinter non è disponibile in questa installazione di Python "
              "(%s)." % exc, file=sys.stderr)
        return 2
    form, base, avviso = _carica_avvio(args)
    try:
        app = finestra.FinestraDesktop()
    except tkinter.TclError as exc:
        print("ERRORE: impossibile aprire la finestra grafica "
              "(display assente?): %s" % exc, file=sys.stderr)
        return 2
    if form is not None:
        app.carica_form(form, base)
    if avviso:
        app.imposta_avviso(avviso)
    app.mainloop()
    return 0


def entrypoint():
    """Console-script wrapper (`n47lens-desktop`): avvia la GUI desktop."""
    raise SystemExit(avvia(sys.argv[1:]))
