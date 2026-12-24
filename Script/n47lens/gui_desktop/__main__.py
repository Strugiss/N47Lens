# -*- coding: utf-8 -*-
"""Avvio della GUI desktop con `python -m n47lens.gui_desktop`."""

import sys

from . import avvia

if __name__ == "__main__":
    raise SystemExit(avvia(sys.argv[1:]))
