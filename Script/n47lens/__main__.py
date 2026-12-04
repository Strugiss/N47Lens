# -*- coding: utf-8 -*-
"""Abilita `python -m n47lens` (dalla cartella Script\\ o via PYTHONPATH)."""

import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
