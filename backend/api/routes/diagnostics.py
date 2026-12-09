"""
Routes de diagnostic et de rechargement.

/diagnostic repond a : "pourquoi NOVA ne voit rien ?"
/refresh force une nouvelle analyse et rend compte de ce qu'il a lu.
/state dit ce que le cache contient, et depuis quand.

CE QUI A CHANGE SUR /refresh :

la route forcait MemoryCache.memory(force=True), qui jetait
l'empreinte et relancait tout. Avec le cache par document, cela
n'a plus de sens : "relancer l'analyse" veut dire recalculer la
memoire et rendre les rapports, pas relire 329 fichiers qui
n'ont pas bouge.

Le bouton "Relancer l'analyse" du Centre de decision relance
donc l'assemblage, et les documents inchanges sont servis par
leur contribution memorisee.

Une purge complete reste possible, et elle est explicite :
POST /refresh avec {"purge": true} vide le cache par document
avant de recalculer. C'est le geste a utiliser quand on doute
du cache — apres une correction du lecteur, par exemple.
"""

from fastapi import APIRouter
from pydantic import BaseModel

from backend.core.memory.memory_cache import (
    MemoryCache,
)
from backend.core.memory.document_cache import (
    DocumentCache,
)
from backend.core.memory.excel_memory_builder import (
    ExcelMemoryBuilder,
)
from backend.core.storage.workspace import (
    Workspace,
)

router = APIRouter()

SUPPORTED = (
    ".xlsx",
    ".xlsm",
    ".pdf",
    ".docx",
    ".csv",
    ".txt",
)


class RefreshRequest(BaseModel):

    purge: bool = False


@router.get("/diagnostic")
def get_diagnostic():

    vault = Workspace.current().documents()

    if not vault.exists():

        return {
            "vault_path": str(vault),
            "vault_exists": False,
            "documents": 0,
            "cache": MemoryCache.state(),
            "document_cache": (
                DocumentCache.state()
            ),
            "message": (
                "Aucun document. Importez vos "
                "fichiers via l'onglet Import."
            ),
        }

    files = []

    for path in sorted(vault.rglob("*")):

        if not path.is_file():

            continue

        if path.suffix.lower() not in SUPPORTED:

            continue

        files.append(
            {
                "name": path.name,
                "path": str(path),
                "extension": path.suffix.lower(),
                "size": path.stat().st_size,
            }
        )

    sales_files = []

    for entry in files:

        if entry["extension"] not in (".xlsx", ".xlsm"):
            continue

        try:

            supported = ExcelMemoryBuilder(
                entry["path"]
            ).supports()

        except Exception:

            supported = False

        if supported:

            sales_files.append(entry)

    return {
        "vault_path": str(vault.resolve()),
        "vault_exists": True,
        "documents": len(files),
        "documents_supportes": files,
        "fichiers_de_ventes": sales_files,
        "cache": MemoryCache.state(),
        "document_cache": DocumentCache.state(),
        "message": (
            "Aucun document. Importez vos "
            "fichiers via l'onglet Import."
            if not files
            else (
                f"{len(files)} document(s) trouve(s), "
                f"dont {len(sales_files)} classeur(s) "
                "de ventes exploitable(s)."
            )
        ),
    }


@router.get("/state")
def get_state():

    return {
        "cache": MemoryCache.state(),
        "document_cache": DocumentCache.state(),
    }


@router.post("/refresh")
def post_refresh(
    payload: RefreshRequest | None = None,
):

    """
    Recalcule la memoire et rend compte.

    purge = false (defaut) : les documents inchanges sont servis
    par le cache par document. Seuls les nouveaux et les modifies
    passent par le lecteur.

    purge = true : le cache par document est vide avant l'analyse.
    Tout est relu. C'est le recalcul de reference, celui qui sert
    a verifier que le cache ne deroge a aucun chiffre.
    """

    purge = bool(
        getattr(payload, "purge", False)
    )

    before = DocumentCache.state()

    if purge:

        DocumentCache.clear()

    memory = MemoryCache.memory(force=True)

    builder = MemoryCache.last_builder()

    reader = getattr(builder, "reader", None)

    inner = getattr(reader, "reader", reader)

    return {
        "success": True,
        "purged": purge,
        "vault_path": getattr(
            builder, "vault_path", ""
        ),
        "clients": len(memory.clients),
        "suppliers": len(memory.suppliers),
        "products": len(memory.products),
        "sales": len(getattr(memory, "sales", [])),
        "revenue": memory.total_revenue,
        "commission": memory.total_commission,
        "aliases_declared": getattr(
            builder, "aliases_declared", 0
        ),
        "reference_sheet": getattr(
            builder, "reference_sheet", ""
        ),
        "sheets_skipped": getattr(
            builder, "sheets_skipped", []
        ),
        "documents_read": getattr(
            builder, "documents_read", []
        ),
        "origins": getattr(inner, "origins", []),
        "unreadable": getattr(
            inner, "unreadable", []
        ),
        "merged": getattr(inner, "merges", []),
        "pending_merges": getattr(
            builder, "pending_merges", []
        ),
        "excel_errors": getattr(
            builder, "excel_errors", []
        ),
        "referential_errors": getattr(
            builder, "referential_errors", []
        ),
        "cache": MemoryCache.state(),
        "document_cache": {
            "before": before,
            "after": DocumentCache.state(),
        },
    }
