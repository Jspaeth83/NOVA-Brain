"""
Import d'un dossier fournisseur complet.

Le navigateur ne transmet jamais de chemin : il transmet le
CONTENU des fichiers, avec leur chemin relatif quand on lui passe
l'attribut webkitdirectory. Le dossier choisi est donc envoye
entier, sous-dossiers compris, et le backend reconstitue
l'arborescence.

C'est essentiel : NOVA deduit le fournisseur et la nature d'un
document de son emplacement ("Tarifs/", "Factures/", "Clients/").
Un import a plat perdrait cette information.

LE CHAMP subfolder ETAIT OBLIGATOIRE, ET C'EST UNE CORRECTION :

il etait declare

    subfolder: str = Form("imports")

Ce qui, dans FastAPI, designe un champ REQUIS — la valeur par
defaut ne s'applique pas a un Form. Un envoi qui omettait le
champ echouait donc en 422 Unprocessable Content, avant meme
d'atteindre le code de rangement.

Il est desormais optionnel : sans lui, les fichiers vont dans
"imports". Le nom explicite continue de faire le nom du
fournisseur.

LE CHAMP files PORTE LE MEME NOM COTE CLIENT : importsService.ts
envoie "files", au pluriel. Les deux fichiers se citent l'un
l'autre, pour qu'un renommage d'un cote ne casse plus l'autre en
silence — c'est exactement ce qui bloquait l'import.
"""

import shutil

from fastapi import (
    APIRouter,
    File,
    Form,
    UploadFile,
)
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


def _safe_relative(name: str) -> str:

    """
    Chemin relatif d'un fichier envoye : on retire le nom du
dossier racine et on neutralise toute remontee.
    """

    clean = str(name or "").replace("\\", "/")

    parts = [
        part
        for part in clean.split("/")
        if part and part not in (".", "..")
    ]

    if not parts:

        return "document"

    return "/".join(parts)


def _strip_root(relative: str) -> str:

    """
    Retire le premier segment quand il correspond au dossier
    racine choisi par l'utilisateur : "Gouts/Tarifs/a.pdf" doit
    devenir "Tarifs/a.pdf", sans le nom du dossier parent.
    """

    parts = relative.split("/")

    if len(parts) <= 1:

        return relative

    return "/".join(parts[1:])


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
async def post_upload(
    files: list[UploadFile] = File(...),
    subfolder: str = Form("imports"),
):

    """
    Recoit un ou plusieurs fichiers et les range dans l'espace de
    travail, en conservant leur arborescence relative.

    files : les documents envoyes. Au moins un.
    subfolder : le nom du dossier de destination, qui devient le
    nom du fournisseur. Facultatif — "imports" par defaut.
    """

    workspace = Workspace.current()

    base = workspace.documents()

    safe_folder = "".join(
        character
        for character in str(subfolder or "imports")
        if character.isalnum()
        or character in " -_."
    ).strip()

    destination_root = base / (
        safe_folder or "imports"
    )

    written = []

    skipped = []

    for upload in files:

        relative = _strip_root(
            _safe_relative(upload.filename or "")
        )

        extension = ""

        if "." in relative:

            extension = "." + relative.rsplit(
                ".", 1
            )[-1].lower()

        if extension not in SUPPORTED:

            skipped.append(relative)

            continue

        target = destination_root / relative

        target.parent.mkdir(
            parents=True, exist_ok=True
        )

        try:

            with target.open("wb") as output:

                shutil.copyfileobj(
                    upload.file, output
                )

        except Exception:

            skipped.append(relative)

            continue

        written.append(
            {
                "name": target.name,
                "relative": str(
                    target.relative_to(base)
                ),
                "size": target.stat().st_size,
            }
        )

    return {
        "success": bool(written),
        "supplier": safe_folder,
        "folder": str(destination_root),
        "documents_count": len(written),
        "skipped_count": len(skipped),
        "documents": written,
        "message": (
            f"{len(written)} document(s) integre(s)"
            + (
                f", {len(skipped)} ignore(s)."
                if skipped
                else "."
            )
        ),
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

    from backend.core.memory.memory_cache import (
        MemoryCache,
    )

    MemoryCache.invalidate()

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

    return Workspace.current().migration_report()


@router.post("/workspace/import")
def post_import(payload: ImportRequest):

    intake = FileIntake()

    result = intake.accept(
        payload.path,
        payload.kind,
        payload.subfolder,
    )

    from backend.core.memory.memory_cache import (
        MemoryCache,
    )

    MemoryCache.invalidate()

    return result
