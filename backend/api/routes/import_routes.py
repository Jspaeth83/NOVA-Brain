from fastapi import APIRouter

from pydantic import BaseModel

from backend.storage.vault.supplier_intake_manager import (
    SupplierIntakeManager,
)

from backend.core.memory.universal_memory_builder_v3 import (
    UniversalMemoryBuilderV3,
)

router = APIRouter()

intake_manager = (
    SupplierIntakeManager()
)

VAULT_PATH = "vault"


class ImportFolderRequest(
    BaseModel
):
    folder_path: str


@router.post("/import/scan")
def scan_supplier_folder(
    payload: ImportFolderRequest,
):

    result = (
        intake_manager.scan_supplier_folder(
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
        "supplier": result[
            "supplier"
        ],
        "folder": result[
            "folder"
        ],
        "documents_count": result[
            "documents_count"
        ],
        "documents": result[
            "documents"
        ],
        "memory": {
            "clients": len(
                memory.clients
            ),
            "suppliers": len(
                memory.suppliers
            ),
            "products": len(
                memory.products
            ),
            "contracts": len(
                memory.contracts
            ),
            "orders": len(
                memory.orders
            ),
            "invoices": len(
                memory.invoices
            ),
            "opportunities": len(
                memory.opportunities
            ),
            "revenue": memory.total_revenue,
            "commission": memory.total_commission,
        },
    }