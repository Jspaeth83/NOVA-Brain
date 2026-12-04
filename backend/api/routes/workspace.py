"""
Routes /workspace : l'espace de travail et l'import de fichiers.

L'utilisateur ne voit jamais de chemin de dossier dans l'interface.
Il ouvre une boite de dialogue, choisit un fichier ou un dossier, et
NOVA le range dans son propre espace.

    GET  /workspace            ou en est le stockage, et la migration
    POST /workspace/import     depose un fichier choisi
    GET  /workspace/migration  compte rendu de la migration
"""

from fastapi import APIRouter
from pydantic import BaseModel

from backend.core.storage.file_intake import (
    FileIntake,
)
from backend.core.storage.workspace import (
    Workspace,
)

router = APIRouter()


class ImportRequest(BaseModel):

    path: str

    kind: str = "document"

    subfolder: str = ""


@router.get("/workspace")
def get_workspace():

    workspace = Workspace.current()

    return {
        "storage": workspace.describe(),
        "note": (
            "NOVA range ses donnees dans le "
            "dossier applicatif de votre "
            "session. Vous n'avez aucun "
            "fichier a manipuler : passez par "
            "l'onglet Import."
        ),
    }


@router.get("/workspace/migration")
def get_migration():

    workspace = Workspace.current()

    return workspace.migration_report()


@router.post("/workspace/import")
def post_import(payload: ImportRequest):

    intake = FileIntake()

    return intake.accept(
        payload.path,
        payload.kind,
        payload.subfolder,
    )
