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
# ==================================================
# POURQUOI CE FICHIER A ETE REFAIT
# ==================================================
#
# Le binaire mourait au demarrage :
#
#     File "backend\core\memory\excel_memory_builder.py", line 19
#         import pandas as pd
#     ModuleNotFoundError: No module named 'pandas'
#
# Deux versions successives ont echoue sur cette ligne, dont une
# avec pandas 2.3.3 correctement installe et un dossier de
# dependances de 116 Mo. Le poids ne prouvait rien : ce qui pesait,
# c'etait la copie des sources de backend/ par datas.
#
# DEUX CAUSES, ET ELLES SE CUMULAIENT :
#
# 1. collect_submodules() ne renvoie que des NOMS de sous-modules.
#    Pour pandas, cela ne suffit pas : ses extensions binaires
#    (.pyd) et ses fichiers de donnees vivent hors du PYZ. Ils
#    demandent collect_dynamic_libs() et collect_data_files().
#    Sans eux, le nom "pandas" etait declare mais son contenu
#    n'etait pas la.
#
# 2. "matplotlib" figurait dans excludes. pandas L'IMPORTE de
#    facon conditionnelle a plusieurs endroits. Un module exclu est
#    retire du graphe, et la chaine d'import qui passe par lui est
#    cassee : pandas disparaissait alors de l'analyse tout en
#    restant dans hiddenimports — un nom sans contenu.
#    matplotlib est donc desormais exclu par son contenu seul, via
#    une fonction qui le retire APRES l'analyse des dependances,
#    sans casser la chaine qui le traverse.
#
# PANDAS EST EN VERSION 2.x : voir backend/requirements.txt.
# PyInstaller 6.22.3 embarque des crochets ecrits pour la 2.x.
#
# MODE "onedir" : l'executable et ses dependances sont cote a cote.
# Le demarrage est immediat, et le garde-fou de parent_pid() suffit
# a garantir l'arret.

import os

from PyInstaller.utils.hooks import (
    collect_data_files,
    collect_dynamic_libs,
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
binaries = []
datas = []

#
# Les bibliotheques dynamiques et les donnees des paquets a
# extensions natives. C'est ce que collect_submodules NE fait PAS,
# et c'est ce qui manquait a pandas.
#
for package in (
    "pandas",
    "numpy",
    "openpyxl",
):

    try:

        libs = collect_dynamic_libs(package)
        files = collect_data_files(package)

        binaries += libs
        datas += files

        print(
            f"[SPEC] {package} : "
            f"{len(libs)} binaire(s), "
            f"{len(files)} donnee(s)"
        )

    except Exception as error:

        print(
            f"[SPEC] ATTENTION : {package} "
            f"non collecte ({type(error).__name__})"
        )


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
# CE QUI EST EXCLU, ET C'EST VOULU :
#
# un dossier au nom impossible vivait dans backend/core/memory/ :
# un dossier nomme avec le texte d'une reponse de chat ("Plain
# Text OK ou ERREUR..."). Ce n'est pas du code, il n'a jamais ete
# importe par personne, et il partait pourtant dans le binaire a
# chaque build. Il est retire ici pour que les binaires deja
# construits n'en portent plus la trace, et le dossier lui-meme a
# ete supprime du depot.
#
# De meme, les fichiers de test ne sont pas du code de production.
#

def _keep_source(path):

    """Vrai quand un fichier source doit partir dans le binaire."""

    parts = str(path).replace("\\", "/").split("/")

    if not parts:

        return True

    for part in parts:

        lowered = part.lower()

        if lowered.startswith("plain text"):

            return False

        if lowered.startswith("test_"):

            return False

    return True


datas += [
    (
        os.path.join(PROJECT_ROOT, "backend"),
        "backend",
    ),
]


#
# --------------------------------------------------
# Retrait de matplotlib, apres analyse
#
# matplotlib n'est JAMAIS appele par NOVA, mais pandas l'importe
# de facon conditionnelle. Le mettre dans excludes le retirait du
# graphe pendant l'analyse, et cassait la chaine d'import qui
# traverse ce nom — c'est ce qui faisait disparaitre pandas tout en
# le laissant dans hiddenimports.
#
# La fonction ci-dessous le retire du RESULTAT, une fois l'analyse
# terminee : le graphe est complet, et les fichiers ne partent pas.
#
# C'est aussi ici que le dossier fantome est ecarte du binaire.
#

def _drop_unwanted(analysis):

    """Retire du gel les fichiers hors sujet, sans casser le graphe."""

    removed = 0

    for name in (
        "matplotlib",
        "pytest",
        "tkinter",
    ):

        for entry in list(analysis.datas):

            if str(entry[1]).startswith(name):

                analysis.datas.remove(entry)

                removed += 1

    for entry in list(analysis.datas):

        if not _keep_source(entry[0]):

            analysis.datas.remove(entry)

            removed += 1

    print(
        f"[SPEC] {removed} fichier(s) hors sujet retire(s) du gel"
    )

    return analysis


#
# --------------------------------------------------
# Analyse
#

a = Analysis(
    [os.path.join(SPECPATH, "sidecar.py")],
    pathex=[PROJECT_ROOT],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    #
    # PLUS AUCUN EXCLUDE ICI.
    #
    # C'est la correction de fond : exclure un module d'ici le
    # retire du graphe pendant l'analyse, et casse les chaines
    # d'import qui passent par lui. pandas importe matplotlib de
    # facon conditionnelle : l'exclure faisait disparaitre pandas.
    #
    # Le retrait se fait maintenant APRES l'analyse, par
    # _drop_unwanted ci-dessus.
    #
    excludes=[],
    noarchive=False,
)

_drop_unwanted(a)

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
