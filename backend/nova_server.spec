# -*- mode: python ; coding: utf-8 -*-
#
# Specification PyInstaller du backend NOVA.
#
# MODE "onedir", PAS "onefile", ET C'EST UN CHOIX DELIBERE :
#
#   en mode onefile, tout le code et les dependances sont extraits
#   dans un dossier temporaire a chaque demarrage. Le lancement prend
#   plusieurs secondes, et surtout le processus reel est un ENFANT
#   du lanceur : l'application de bureau ne peut pas l'arreter, et un
#   serveur orphelin garderait le port 8000 occupe.
#
#   en mode onedir, le dossier contient l'executable et ses
#   dependances cote a cote. Le demarrage est immediat, et le
#   garde-fou de parent_pid() suffit a garantir l'arret.

from PyInstaller.utils.hooks import (
    collect_submodules,
)

hiddenimports = []

#
# uvicorn choisit dynamiquement son boucle d'evenements et son
# implementation HTTP : l'analyse statique ne les voit pas.
#
hiddenimports += collect_submodules("uvicorn")

#
# FastAPI et pydantic resolvent certains modules a l'execution.
#
hiddenimports += collect_submodules("pydantic")

#
# Les modules de NOVA sont charges par chemin, y compris les
# sous-modules de routes.
#
hiddenimports += collect_submodules("backend")

#
# openpyxl, pdfplumber et pypdf chargeont des moteurs a l'execution.
#
for module in (
    "openpyxl",
    "pdfplumber",
    "pypdf",
    "pypdfium2",
    "docx",
    "pptx",
    "requests",
):

    try:

        hiddenimports += collect_submodules(module)

    except Exception:

        pass


a = Analysis(
    ["backend/sidecar.py"],
    pathex=["."],
    binaries=[],
    datas=[],
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        "tkinter",
        "matplotlib",
        "numpy",
        "pandas",
        "PIL",
        "pytest",
    ],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="nova-server",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=True,
    disable_windowed_traceback=False,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="nova-server",
)
