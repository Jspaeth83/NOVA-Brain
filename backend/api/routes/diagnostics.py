"""
Routes de diagnostic et de rechargement.

/diagnostic repond a : "pourquoi NOVA ne voit rien ?" et montre
l'emplacement REEL lu par le moteur.
"""

from fastapi import APIRouter

from backend.core.memory.universal_memory_builder_v3 import (
    UniversalMemoryBuilderV3,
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


@router.get("/diagnostic")
def get_diagnostic():

    vault = Workspace.current().documents()

    if not vault.exists():

        return {
            "vault_path": str(vault),
            "vault_exists": False,
            "documents": 0,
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


@router.post("/refresh")
def post_refresh():

    builder = UniversalMemoryBuilderV3()

    memory = builder.build()

    reader = builder.reader

    return {
        "success": True,
        "vault_path": builder.vault_path,
        "clients": len(memory.clients),
        "suppliers": len(memory.suppliers),
        "products": len(memory.products),
        "sales": len(getattr(memory, "sales", [])),
        "revenue": memory.total_revenue,
        "commission": memory.total_commission,
        "aliases_declared": builder.aliases_declared,
        "reference_sheet": builder.reference_sheet,
        "sheets_skipped": builder.sheets_skipped,
        "documents_read": builder.documents_read,
        "origins": getattr(reader, "origins", []),
        "unreadable": getattr(reader, "unreadable", []),
        "merged": getattr(reader, "merges", []),
        "pending_merges": builder.pending_merges,
        "excel_errors": builder.excel_errors,
        "referential_errors": builder.referential_errors,
    }
