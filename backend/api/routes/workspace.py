"""
Routes /workspace : l'espace de travail et l'import de fichiers.

    GET  /workspace              ou en est le stockage
    GET  /workspace/documents    ce que le moteur voit reellement
    POST /workspace/import       fichier par son chemin (bureau)
    POST /workspace/upload       fichier par son contenu (navigateur)
    POST /workspace/clear        vide les documents importes
    GET  /workspace/migration    compte rendu de la migration

NOTE SUR L'UPLOAD : le navigateur ne transmet jamais de chemin,
uniquement le contenu du fichier. La route recoit donc un corps
multipart. Elle lit le fichier par morceaux et l'ecrit dans
l'espace de travail, sans dependance supplementaire cote
frontend.
"""

import shutil

from fastapi import APIRouter, File, UploadFile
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


@router.post("/workspace/upload")
async def post_upload(file: UploadFile = File(...)):

    workspace = Workspace.current()

    name = (file.filename or "document").replace(
        "\\", "/"
    ).split("/")[-1]

    extension = ""

    if "." in name:

        extension = "." + name.rsplit(
            ".", 1
        )[-1].lower()

    if extension not in SUPPORTED:

        return {
            "success": False,
            "message": (
                "Type non pris en charge : "
                f"{extension or 'inconnu'}"
            ),
            "supplier": "",
            "folder": "",
            "documents_count": 0,
            "documents": [],
        }

    destination = workspace.imports()

    destination.mkdir(parents=True, exist_ok=True)

    target = destination / name

    try:

        with target.open("wb") as output:

            shutil.copyfileobj(
                file.file, output
            )

    except Exception as error:

        return {
            "success": False,
            "message": (
                "Ecriture impossible : "
                f"{type(error).__name__}"
            ),
            "supplier": "",
            "folder": "",
            "documents_count": 0,
            "documents": [],
        }

    return {
        "success": True,
        "message": f"{name} integre a NOVA.",
        "supplier": "",
        "folder": str(destination),
        "documents_count": 1,
        "documents": [
            {
                "name": name,
                "path": str(target),
                "extension": extension,
                "size": target.stat().st_size,
            }
        ],
    }


@router.post("/workspace/clear")
def post_clear():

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
