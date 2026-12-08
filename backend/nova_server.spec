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
# LE SILENCE EST DESORMAIS INTERDIT, ET C'EST LA CORRECTION DE FOND :
#
# la version precedente enveloppait chaque collect_submodules dans
# un try/except qui avalait l'erreur. Quand un moteur n'etait pas
# embarque, le build se terminait AVEC SUCCES en produisant un
# binaire qui mourait a l'execution :
#
#     ModuleNotFoundError: No module named 'pandas'
#     [PYI-18008:ERROR] Failed to execute script 'sidecar'
#
# On ne decouvrait donc le probleme qu'en ouvrant l'application.
# Desormais chaque moteur est verifie : ce qui manque est NOMME, et
# un module vital fait echouer le build immediatement.
#
# PANDAS EN VERSION 2.x : voir backend/requirements.txt. PyInstaller
# 6.22.3 ne suit pas encore l'arbre de la 3.x.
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


#
# --------------------------------------------------
# Verification de pandas AVANT le gel
#
# Un build qui ne peut pas embarquer pandas ne doit pas aller au
# bout : mieux vaut un echec net ici qu'un binaire mort decouvert
# a l'ouverture de l'interface.
#

try:

    import pandas

    print(
        "[SPEC] pandas "
        f"{pandas.__version__} "
        f"depuis {os.path.dirname(pandas.__file__)}"
    )

    PANDAS_MAJOR = int(
        str(pandas.__version__).split(".")[0]
    )

    if PANDAS_MAJOR >= 3:

        raise SystemExit(
            "\n"
            "[SPEC] ARRET : pandas "
            f"{pandas.__version__} est installe.\n"
            "PyInstaller 6.22.3 embarque des crochets "
            "ecrits pour pandas 2.x : avec la 3.x, le "
            "build reussit mais n'embarque RIEN, et le "
            "binaire meurt a l'execution.\n"
            "Installe la branche 2.x puis relance :\n"
            "    python -m pip install "
            "\"pandas>=2.2,<3\"\n"
        )

except ImportError:

    raise SystemExit(
        "\n"
        "[SPEC] ARRET : pandas est introuvable dans "
        "l'interpreteur qui lance PyInstaller.\n"
        "C'est cet interpreteur qui decide de ce qui "
        "entre dans le binaire.\n"
        "Installe les dependances puis relance :\n"
        "    python -m pip install -r "
        "backend/requirements.txt\n"
    )


#
# --------------------------------------------------
# Modules a embarquer
#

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
# --------------------------------------------------
# Moteurs de lecture et de service
#
# PANDAS EST VITAL : excel_memory_builder.py l'importe au niveau
# module, et diagnostics.py importe ce fichier au niveau module.
# Sans lui, le backend meurt avant d'avoir servi la moindre
# requete — donc avant d'afficher le moindre document.
#

VITAL = (
    "pandas",
    "numpy",
    "openpyxl",
    "fastapi",
    "uvicorn",
    "pydantic",
)

OPTIONAL = (
    "pdfplumber",
    "pypdf",
    "pypdfium2",
    "docx",
    "pptx",
    "requests",
)

missing_vital = []
missing_optional = []

for module in VITAL + OPTIONAL:

    try:

        submodules = collect_submodules(module)

    except Exception as error:

        if module in VITAL:

            missing_vital.append(
                f"{module} ({type(error).__name__})"
            )

        else:

            missing_optional.append(
                f"{module} ({type(error).__name__})"
            )

        continue

    hiddenimports += submodules

    print(
        f"[SPEC] {module} : "
        f"{len(submodules)} sous-module(s)"
    )

if missing_optional:

    print(
        "[SPEC] ATTENTION, moteurs absents : "
        + ", ".join(missing_optional)
    )

    print(
        "[SPEC] Les formats correspondants ne seront "
        "pas lisibles dans le binaire."
    )

if missing_vital:

    raise SystemExit(
        "\n"
        "[SPEC] ARRET : modules VITAUX absents : "
        + ", ".join(missing_vital)
        + "\n"
        "Un binaire sans eux meurt au demarrage.\n"
        "Installe-les puis relance :\n"
        "    python -m pip install -r "
        "backend/requirements.txt\n"
    )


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
    # exclu. La liste est courte a dessein : matplotlib et pytest
    # ne sont jamais importes par le backend, tkinter non plus.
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
