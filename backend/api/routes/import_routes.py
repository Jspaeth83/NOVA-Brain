"""
Route /import/scan.

L'interface ouvre la boite de dialogue du systeme, l'utilisateur
choisit un dossier, et le backend range son contenu dans l'espace
de travail de NOVA avant de reconstruire la memoire.

CE QUI ETAIT CASSE, ET C'EST LA CORRECTION :

cette route passait par SupplierIntakeManager, qui range sous un
chemin RELATIF —

    VAULT_PATH = "vault"
    vault/Suppliers/<nom du dossier>

— resolu depuis le dossier du processus en cours. En mode de
developpement, ce dossier est frontend/src-tauri/target/debug :
le "vault" n'y existe pas, et le contenu partait dans un
emplacement que NOVA ne relit jamais.

Resultat visible : le selecteur de dossier s'ouvrait, on
choisissait un dossier, et RIEN ne se transferait. Aucune erreur,
aucun document en plus — juste un silence.

Le probleme etait plus profond qu'un chemin : SupplierIntakeManager
ecivait dans SON vault, alors que tout le reste de NOVA lit
C:\\Users\\<utilisateur>\\AppData\\Roaming\\NOVA\\documents. Deux
emplacements pour la meme chose, et l'import utilisait celui que
personne ne lit.

La route passe desormais par FileIntake, le meme que
/workspace/import : une seule destination, celle que NOVA
surveille.

Elle renvoie aussi un compte reel de ce qui a ete copie, pour que
l'interface puisse dire autre chose que "rien ne s'est passe".
"""

from pathlib import Path

from fastapi import APIRouter
from pydantic import BaseModel

from backend.core.storage.file_intake import (
    FileIntake,
)
from backend.core.memory.memory_cache import (
    MemoryCache,
)

router = APIRouter()


class ImportFolderRequest(BaseModel):

    folder_path: str


def _count_documents(folder: Path) -> int:

    """Combien de fichiers lisibles le dossier contient, en tout."""

    if not folder.is_dir():

        return 0

    total = 0

    for path in folder.rglob("*"):

        if not path.is_file():

            continue

        if path.suffix.lower() not in (
            FileIntake.DOCUMENT_EXTENSIONS
        ):
            continue

        total += 1

    return total


@router.post("/import/scan")
def scan_supplier_folder(
    payload: ImportFolderRequest,
):

    """
    Range un fichier ou un dossier choisi par l'utilisateur, puis
    invalide le cache pour que la prochaine lecture reprenne les
    nouveaux documents.
    """

    source = Path(
        str(payload.folder_path)
    ).expanduser()

    if not source.exists():

        return {
            "success": False,
            "supplier": "",
            "folder": str(source),
            "documents_count": 0,
            "imported": 0,
            "documents": [],
            "message": (
                "Chemin introuvable : "
                f"{source}"
            ),
        }

    before = 0

    intake = FileIntake()

    try:

        if source.is_dir():

            before = _count_documents(source)

            result = intake.accept_folder(
                source,
                "supplier",
            )

            destination = (
                intake.paths.suppliers()
                / source.name
            )

            supplier = source.name

        else:

            before = 1

            result = intake.accept(
                str(source),
                "supplier",
            )

            destination = (
                intake.paths.suppliers()
            )

            supplier = "Import Manuel"

    except Exception as error:

        return {
            "success": False,
            "supplier": "",
            "folder": str(source),
            "documents_count": 0,
            "imported": 0,
            "documents": [],
            "message": (
                "Import impossible : "
                f"{type(error).__name__}"
            ),
        }

    if not result.get("success"):

        return {
            "success": False,
            "supplier": supplier,
            "folder": str(destination),
            "documents_count": 0,
            "imported": 0,
            "documents": [],
            "message": result.get(
                "message", "Import impossible."
            ),
        }

    #
    # Le cache portait l'ancienne liste de documents : on le
    # vide pour que la prochaine analyse voie les nouveaux.
    #
    MemoryCache.invalidate()

    imported = result.get(
        "imported",
        1 if source.is_file() else 0,
    )

    return {
        "success": True,
        "supplier": supplier,
        "folder": str(destination),
        "documents_count": imported,
        "imported": imported,
        "found": before,
        "documents": [],
        "message": (
            f"{imported} fichier(s) integres "
            f"a NOVA depuis {source.name}."
            if imported
            else (
                f"Aucun fichier lisible dans "
                f"{source.name}."
            )
        ),
    }
