# -*- mode: python ; coding: utf-8 -*-
#
# Specification PyInstaller du backend NOVA.
#
# CHEMINS : le fichier .spec est dans backend/. PyInstaller resout
# les chemins qui lui sont donnes RELATIVEMENT AU DOSSIER DU SPEC.
# Le point d'entree est donc "sidecar.py".
#
# pathex porte la RACINE du projet, pour que l'import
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
# Trois precautions se cumulent ici : un import explicite dans
# sidecar.py, collect_submodules, et la copie des sources dans
# datas.
#
# PANDAS N'EST PLUS EXCLU, ET C'EST UNE CORRECTION IMPORTANTE :
#
# une version precedente l'excluait pour alleger le binaire. Or
# backend/core/memory/excel_memory_builder.py importe pandas pour
# lire les fichiers Excel de l'utilisateur — c'est le coeur du
# travail de NOVA. Sans lui, le backend demarrait puis mourait :
#
#     ModuleNotFoundError: No module named 'pandas'
#
# On n'exclut plus que ce qui n'est vraiment jamais appele.
#
# MODE "onedir" : l'executable et ses dependances sont cote a cote.
# Le demarrage est immediat, et le garde-fou de parent_pid() suffit
# a garantir l'arret.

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
# Les moteurs de lecture de documents. pandas en fait partie : il
# porte la lecture des classeurs.
#
for module in (
    "openpyxl",
    "pdfplumber",
    "pypdf",
    "pypdfium2",
    "docx",
    "pptx",
    "requests",
    "pandas",
):

    try:

        hiddenimports += collect_submodules(module)

    except Exception:

        pass

#
# Le paquet backend lui-meme, en fichiers sources : certains
# modules sont charges par chemin de fichier plutot que par
# import.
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
    #
    # Seul ce qui n'est jamais appele par l'application est
    # exclu. La liste est courte a dessein.
    #
    excludes=[
        "tkinter",
        "matplotlib",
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
