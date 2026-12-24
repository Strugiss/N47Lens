# -*- mode: python ; coding: utf-8 -*-
"""Spec PyInstaller onedir di N47Lens (D24, F6-F7).

Bundle GUI-only (finestra desktop tkinter/ttk): su Windows senza console,
su Linux con console (lo script `n47lens.sh` lo avvia dal terminale).
Uso: python -m PyInstaller --clean --noconfirm Packaging/N47Lens.spec
"""

import sys
from pathlib import Path

RADICE = Path(SPECPATH).resolve().parent

analysis = Analysis(
    [str(RADICE / "Packaging" / "entrypoint_desktop.py")],
    pathex=[str(RADICE / "Script")],
    binaries=[],
    datas=[
        (str(RADICE / "n47lens.example.toml"), "."),
        (str(RADICE / "LICENSE"), "."),
        (str(RADICE / "Packaging" / "LEGGIMI.txt"), "."),
        (str(RADICE / "CHANGELOG.md"), "."),
    ],
    hiddenimports=[
        "tkinter",
        "tkinter.ttk",
        "tkinter.scrolledtext",
        "tkinter.filedialog",
        "tkinter.messagebox",
        "n47lens.i18n.it",
        "n47lens.i18n.en",
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["pytest", "mypy", "ruff", "build", "setuptools", "pip", "n47lens.gui"],
    noarchive=False,
)

pyz = PYZ(analysis.pure)

exe = EXE(
    pyz,
    analysis.scripts,
    [],
    exclude_binaries=True,
    name="N47Lens",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=(sys.platform != "win32"),
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    analysis.binaries,
    analysis.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="N47Lens",
)
