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

DEUX GESTES :

  reveal=False  ouvre le FICHIER avec son application par defaut ;
  reveal=True   ouvre le DOSSIER qui le contient, l'element
                selectionne, sans rien lancer.

SECURITE : NOVA n'ouvre que ce qui se trouve sous un emplacement
qu'il connait. La liste vient des lecteurs de chemin de
l'application elle-meme, pas d'une liste ecrite a la main :

  - le dossier de donnees de NOVA, et tout ce qu'il contient ;
  - le dossier Documents de l'utilisateur, et ses variantes ;
  - les dossiers que NOVA expose par ailleurs (imports, exports).

Un chemin hors de ces racines est refuse : une requete ne doit pas
pouvoir faire ouvrir n'importe quoi sur le disque. Mais la liste
est large a dessein — refuser un dossier que l'utilisateur a
lui-meme depose serait un faux refus, et c'est exactement ce qui
bloquait l'ouverture des dossiers fournisseurs ranges ailleurs.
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
    Les racines autorisees, rassemblees depuis l'application
    elle-meme. On interroge chaque lecteur de chemin disponible
    plutot que d'en dresser une liste fixe.
    """

    roots: List[Path] = []

    def add(candidate) -> None:

        if not candidate:

            return

        try:

            path = Path(str(candidate)).expanduser()

        except (TypeError, ValueError):

            return

        if path.is_dir():

            try:

                resolved = path.resolve()

            except OSError:

                return

            if resolved not in roots:

                roots.append(resolved)

    home = Path.home()

    for candidate in (
        home / "Documents",
        home / "OneDrive" / "Documents",
        home / "Documenti",
        home / "Bureau",
        home / "Desktop",
    ):

        add(candidate)

    #
    # Les emplacements que NOVA declare lui-meme. C'est la source
    # qui compte : racine de donnees, documents, imports, ainsi
    # que le dossier choisi par l'utilisateur a l'import.
    #
    workspace = Workspace.current()

    for method in (
        "root",
        "documents",
        "imports",
        "suppliers",
        "mailbox",
        "config",
        "logs",
    ):

        reader = getattr(workspace, method, None)

        if reader is None:

            continue

        try:

            add(reader())

        except Exception:

            continue

    try:

        add(workspace.paths.root)

    except Exception:

        pass

    return roots


def _allowed(target: Path) -> bool:

    if not target.exists():

        return False

    try:

        resolved = target.resolve()

    except OSError:

        return False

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

    Le geste depend de la plateforme, mais le contrat est le
    meme : le document s'ouvre dans son application, ou son
    dossier s'ouvre dans l'explorateur.
    """

    if target.is_dir() or reveal:

        folder = target if target.is_dir() else target.parent

        if sys.platform.startswith("win"):

            if target.is_dir():

                os.startfile(str(folder))

            else:

                subprocess.Popen(
                    ["explorer", f"/select,{target}"]
                )

        elif sys.platform == "darwin":

            if target.is_dir():

                subprocess.Popen(["open", str(folder)])

            else:

                subprocess.Popen(
                    ["open", "-R", str(target)]
                )

        else:

            subprocess.Popen(["xdg-open", str(folder)])

        return {
            "success": True,
            "method": "folder",
            "path": str(target),
            "message": (
                "Dossier ouvert dans l'explorateur."
                if target.is_dir()
                else "Dossier ouvert, document selectionne."
            ),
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
                "dossiers que NOVA connait."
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
