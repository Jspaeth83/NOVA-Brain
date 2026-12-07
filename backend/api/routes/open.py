"""
Ouverture des fichiers et dossiers de NOVA sur la machine.

POURQUOI COTE BACKEND : l'interface tourne dans une fenetre Tauri
ou un onglet de navigateur. Ni l'une ni l'autre ne peut lancer
Excel, Word ou l'explorateur autrement qu'en revelant le dossier.
Le backend, lui, tourne sur la machine : c'est lui qui peut appeler
le systeme et ouvrir un document avec son application par defaut.

UN SEUL POINT D'ENTREE : tout document produit ou importe par NOVA
passe par ici. Un classeur de commande, un dossier de fournisseur,
un document importe : le geste est le meme.

TROIS NIVEAUX, du plus riche au plus modeste :

  1. ouverture du FICHIER avec son application par defaut ;
  2. ouverture du DOSSIER qui le contient, l'element selectionne ;
  3. le chemin seul, quand rien n'est possible.

SECURITE : seuls les emplacements connus de NOVA sont ouvrables —
le dossier Documents de l'utilisateur, son dossier de donnees, et
les dossiers de travail declares. Un chemin hors de ces racines est
refuse, pour qu'une requete ne puisse pas faire ouvrir n'importe
quoi sur le disque.
"""

import os
import subprocess
import sys
from pathlib import Path
from typing import Any
from typing import Dict
from typing import List

from fastapi import APIRouter
from pydantic import BaseModel

from backend.core.storage.workspace import (
    Workspace,
)

router = APIRouter()


class OpenPayload(BaseModel):

    path: str = ""

    reveal: bool = False


def _roots() -> List[Path]:

    """
    Les racines autorisees. Tout chemin hors de ces dossiers est
    refuse : NOVA n'ouvre que ce qui lui appartient ou ce que
    l'utilisateur a lui-meme importe.
    """

    home = Path.home()

    roots: List[Path] = []

    for candidate in (
        home / "Documents",
        home / "OneDrive" / "Documents",
        home / "Documenti",
    ):

        if candidate.is_dir():

            roots.append(candidate.resolve())

    roots.append(home.resolve())

    workspace = Workspace.current()

    for method in ("root", "config", "data"):

        reader = getattr(workspace, method, None)

        if reader is None:

            continue

        try:

            value = reader()

        except Exception:

            continue

        if value:

            roots.append(Path(value).resolve())

    return roots


def _allowed(target: Path) -> bool:

    if not target.exists():

        return False

    resolved = target.resolve()

    for root in _roots():

        try:

            resolved.relative_to(root)

        except ValueError:

            continue

        return True

    return False


def _open(target: Path, reveal: bool) -> Dict[str, Any]:

    """
    Ouvre le fichier, ou le dossier qui le contient.
    """

    if reveal or target.is_dir():

        folder = target if target.is_dir() else target.parent

        if sys.platform.startswith("win"):

            if target.is_dir():

                os.startfile(str(folder))

            else:

                subprocess.Popen(
                    ["explorer", "/select,", str(target)]
                )

        elif sys.platform == "darwin":

            subprocess.Popen(["open", "-R", str(target)])

        else:

            subprocess.Popen(["xdg-open", str(folder)])

        return {
            "success": True,
            "method": "folder",
            "path": str(target),
            "message": "Dossier ouvert dans l'explorateur.",
        }

    if sys.platform.startswith("win"):

        os.startfile(str(target))

    elif sys.platform == "darwin":

        subprocess.Popen(["open", str(target)])

    else:

        subprocess.Popen(["xdg-open", str(target)])

    return {
        "success": True,
        "method": "file",
        "path": str(target),
        "message": "Document ouvert.",
    }


@router.post("/open")
def post_open(payload: OpenPayload):

    """
    Ouvre un document, ou le dossier qui le contient.

    reveal=True selectionne l'element dans l'explorateur au lieu
    de lancer son application : utile pour un classeur qu'on veut
    deplacer plutot qu'ouvrir.
    """

    if not payload.path:

        return {
            "success": False,
            "method": "none",
            "message": "Aucun chemin transmis.",
        }

    target = Path(payload.path).expanduser()

    if not target.exists():

        return {
            "success": False,
            "method": "none",
            "path": str(target),
            "message": "Ce document n'existe plus.",
        }

    if not _allowed(target):

        return {
            "success": False,
            "method": "none",
            "path": str(target),
            "message": (
                "Ouverture refusee : ce chemin est hors des "
                "dossiers de NOVA."
            ),
        }

    try:

        return _open(target, payload.reveal)

    except Exception as error:

        return {
            "success": False,
            "method": "none",
            "path": str(target),
            "message": (
                "Ouverture impossible : "
                f"{type(error).__name__}"
            ),
        }


@router.get("/open/roots")
def get_roots():

    """
    Les dossiers ouvrables. L'interface s'en sert pour dire a
    l'utilisateur ou NOVA peut l'emmener.
    """

    return {"roots": [str(root) for root in _roots()]}
