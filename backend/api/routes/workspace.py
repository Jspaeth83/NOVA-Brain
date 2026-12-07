"""
Routes /workspace : l'espace de travail et l'import de fichiers.

L'utilisateur ne voit jamais de chemin de dossier dans l'interface.

    GET  /workspace              ou en est le stockage, et la migration
    GET  /workspace/documents    ce que le moteur voit REELLEMENT
    POST /workspace/import       depose un fichier choisi
    POST /workspace/clear        vide les documents importes
    GET  /workspace/migration    compte rendu de la migration

/workspace/clear n'efface pas la configuration (domaines, veille) :
il ne retire que les documents, pour permettre un essai a zero sans
supprimer son dossier de donnees entier.
"""

import shutil

from fastapi import APIRouter
from pydantic import BaseModel

from backend.core.storage.file_intake import (
    FileIntake,
)
from backend.core.storage.workspace import (
    Workspace,
)

router = APIRouter()

SUPPORTED = (
    ".xlsx",
    ".xlsm",
    ".xls",
    ".csv",
    ".pdf",
    ".docx",
    ".pptx",
    ".txt",
)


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


@router.get("/workspace/documents")
def get_documents():

    documents = Workspace.current().documents()

    files = []

    if documents.exists():

        for path in sorted(documents.rglob("*")):

            if not path.is_file():

                continue

            if path.suffix.lower() not in SUPPORTED:

                continue

            files.append(
                {
                    "name": path.name,
                    "relative": str(
                        path.relative_to(documents)
                    ),
                    "size": path.stat().st_size,
                }
            )

    return {
        "root": str(documents),
        "count": len(files),
        "documents": files,
    }


@router.post("/workspace/clear")
def post_clear():

    """
    Retire les documents importes, sans toucher a la
    configuration. Le dossier reapparait vide pour le moteur.
    """

    workspace = Workspace.current()

    documents = workspace.documents()

    removed = 0

    for folder in (
        documents / "imports",
        documents / "suppliers",
    ):

        if not folder.exists():

            continue

        for path in sorted(folder.rglob("*")):

            if not path.is_file():

                continue

            if path.suffix.lower() not in SUPPORTED:

                continue

            try:

                path.unlink()

                removed += 1

            except OSError:

                continue

    return {
        "success": True,
        "removed": removed,
        "root": str(documents),
        "message": (
            f"{removed} document(s) retire(s). "
            "La configuration est conservee."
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
