"""
Route /import/scan.

Copie la selection dans le vault puis reconstruit la memoire
metier, en renvoyant le resume reel de ce qui a ete lu.
"""

from fastapi import APIRouter
from pydantic import BaseModel

from backend.core.memory.universal_memory_builder_v3 import (
    UniversalMemoryBuilderV3,
)
from backend.storage.vault.supplier_intake_manager import (
    SupplierIntakeManager,
)

router = APIRouter()

intake_manager = SupplierIntakeManager()

VAULT_PATH = "vault"


class ImportFolderRequest(BaseModel):

    folder_path: str


def _memory_payload(memory):

    return {
        "clients": len(memory.clients),
        "suppliers": len(memory.suppliers),
        "products": len(memory.products),
        "contracts": len(memory.contracts),
        "orders": len(memory.orders),
        "invoices": len(memory.invoices),
        "opportunities": len(
            memory.opportunities
        ),
        "sales": len(
            getattr(memory, "sales", [])
        ),
        "revenue": memory.total_revenue,
        "commission": (
            memory.total_commission
        ),
    }


@router.post("/import/scan")
def scan_supplier_folder(
    payload: ImportFolderRequest,
):

    result = (
        intake_manager
        .scan_supplier_folder(
            payload.folder_path
        )
    )

    memory = (
        UniversalMemoryBuilderV3(
            VAULT_PATH
        ).build()
    )

    return {
        "success": True,
        "supplier": result["supplier"],
        "folder": result["folder"],
        "documents_count": (
            result["documents_count"]
        ),
        "documents": result[
            "documents"
        ],
        "memory": _memory_payload(
            memory
        ),
    }
