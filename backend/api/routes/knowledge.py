from fastapi import APIRouter

from backend.core.memory.universal_memory_builder_v3 import (
    UniversalMemoryBuilderV3,
)

router = APIRouter()

VAULT_PATH = "vault"


@router.get("/knowledge")
def get_knowledge():

    memory = (
        UniversalMemoryBuilderV3(
            VAULT_PATH
        ).build()
    )

    return {
        "suppliers": len(
            memory.suppliers
        ),
        "documents": (
            len(memory.contracts)
            + len(memory.orders)
            + len(memory.invoices)
        ),
        "products": len(
            memory.products
        ),
        "offers": len(
            memory.opportunities
        ),
        "contacts": 0,
    }