# -*- mode: python ; coding: utf-8 -*-
#
# Specification PyInstaller du backend NOVA.
#
# CHEMINS : le fichier .spec est dans backend/. PyInstaller resout
# les chemins qui lui sont donnes RELATIVEMENT AU DOSSIER DU SPEC.
# Le point d'entree est donc "sidecar.py", et non "backend/sidecar.py"
# — une version precedente doublait le nom du dossier et echouait.
#
# pathex doit porter la RACINE du projet, pour que l'import
# "backend.api.main:app" soit resolvable depuis le binaire gele.
#
# POURQUOI LE PAQUET EST AUSSI DANS datas ET hiddenimports :
#
# uvicorn recoit le nom du module sous forme de CHAINE et le charge
# a l'execution. L'analyse statique ne suit pas une chaine de
# caracteres : sans precaution, le paquet backend n'est pas
# embarque et l'executable meurt au demarrage avec
#
#     ModuleNotFoundError: No module named 'backend.api'
#
# Trois precautions se cumulent donc ici :
#
#   1. un import explicite dans sidecar.py, que l'analyse suit ;
#   2. collect_submodules, qui liste tout le paquet ;
#   3. datas, qui copie les fichiers du paquet a cote du binaire,
#      pour les cas ou un module est charge par chemin de fichier.
#
# MODE "onedir", PAS "onefile", ET C'EST UN CHOIX DELIBERE :
#
#   en mode onefile, tout est extrait dans un dossier temporaire a
#   chaque demarrage. Le lancement prend plusieurs secondes, et
#   surtout le processus reel est un ENFANT du lanceur : l'application
#   de bureau ne peut pas l'arreter, et un serveur orphelin garderait
#   le port 8000 occupe.
#
#   en mode onedir, l'executable et ses dependances sont cote a cote.
#   Le demarrage est immediat, et le garde-fou de parent_pid() suffit
#   a garantir l'arret.

import os

from PyInstaller.utils.hooks import (
    collect_submodules,
)

PROJECT_ROOT = os.path.abspath(
    os.path.join(SPECPATH, "..")
)

hiddenimports = []

#
# uvicorn choisit dynamiquement sa boucle d'evenements et son
# implementation HTTP : l'analyse statique ne les voit pas.
#
hiddenimports += collect_submodules("uvicorn")

#
# FastAPI et pydantic resolvent certains modules a l'execution.
#
hiddenimports += collect_submodules("fastapi")
hiddenimports += collect_submodules("pydantic")

#
# Les modules de NOVA sont charges par chemin, y compris les
# sous-modules de routes.
#
hiddenimports += collect_submodules("backend")

#
# openpyxl, pdfplumber et pypdf chargent des moteurs a l'execution.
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

#
# Le paquet backend lui-meme, en fichiers sources. Certains modules
# de NOVA sont charges par chemin de fichier plutot que par import :
# les copier garantit qu'ils sont trouvables dans le binaire gele.
#
datas = [
    (
        os.path.join(PROJECT_ROOT, "backend"),
        "backend",
    ),
]


a = Analysis(
    [os.path.join(SPECPATH, "sidecar.py")],
    pathex=[PROJECT_ROOT],
    binaries=[],
    datas=datas,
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
