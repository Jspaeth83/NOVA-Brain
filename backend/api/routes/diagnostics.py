"""
Routes de diagnostic et de rechargement.

/diagnostic repond a : "pourquoi NOVA ne voit rien ?"
/refresh relance l'analyse et rend compte de ce qu'il a lu :
feuille de reference, documents, origine des fournisseurs, et
libelles rapproches.
"""

from pathlib import Path

from fastapi import APIRouter

from backend.core.memory.universal_memory_builder_v3 import (
    UniversalMemoryBuilderV3,
)
from backend.core.memory.excel_memory_builder import (
    ExcelMemoryBuilder,
)

router = APIRouter()

VAULT_PATH = "vault"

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

    vault = Path(VAULT_PATH)

    if not vault.exists():

        return {
            "vault_path": VAULT_PATH,
            "vault_exists": False,
            "message": (
                "Le dossier vault n'existe pas "
                "a cet emplacement. Lancez "
                "l'application depuis la racine "
                "du projet."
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
                "extension": (
                    path.suffix.lower()
                ),
                "size": path.stat().st_size,
            }
        )

    sales_files = []

    for entry in files:

        if entry["extension"] not in (
            ".xlsx",
            ".xlsm",
        ):
            continue

        try:

            builder = ExcelMemoryBuilder(
                entry["path"]
            )

            supported = builder.supports()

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
            "Aucun document dans le vault. "
            "Importez un dossier via l'onglet "
            "Import."
            if not files
            else (
                f"{len(files)} document(s) "
                f"trouve(s), dont "
                f"{len(sales_files)} "
                "classeur(s) de ventes "
                "exploitable(s)."
            )
        ),
    }


@router.post("/refresh")
def post_refresh():

    builder = UniversalMemoryBuilderV3(
        VAULT_PATH
    )

    memory = builder.build()

    reader = builder.reader

    return {
        "success": True,
        "clients": len(memory.clients),
        "suppliers": len(
            memory.suppliers
        ),
        "products": len(
            memory.products
        ),
        "sales": len(
            getattr(memory, "sales", [])
        ),
        "revenue": memory.total_revenue,
        "commission": (
            memory.total_commission
        ),
        "aliases_declared": (
            builder.aliases_declared
        ),
        "reference_sheet": (
            builder.reference_sheet
        ),
        "sheets_skipped": (
            builder.sheets_skipped
        ),
        "documents_read": (
            builder.documents_read
        ),
        "origins": getattr(
            reader,
            "origins",
            [],
        ),
        "unreadable": getattr(
            reader,
            "unreadable",
            [],
        ),
        "merged": getattr(
            reader,
            "merges",
            [],
        ),
        "pending_merges": (
            builder.pending_merges
        ),
        "excel_errors": (
            builder.excel_errors
        ),
        "referential_errors": (
            builder.referential_errors
        ),
    }
