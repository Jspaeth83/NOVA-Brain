from fastapi import APIRouter

from backend.core.memory.universal_memory_builder_v3 import (
    UniversalMemoryBuilderV3,
)

router = APIRouter()

VAULT_PATH = "vault"


@router.get("/suppliers")
def get_suppliers():

    memory = (
        UniversalMemoryBuilderV3(
            VAULT_PATH
        ).build()
    )

    suppliers = []

    product_count_by_supplier = {}

    for product in memory.products:

        supplier = product.get(
            "supplier",
            "Inconnu",
        )

        product_count_by_supplier[
            supplier
        ] = (
            product_count_by_supplier.get(
                supplier,
                0,
            )
            + 1
        )

    for supplier in memory.suppliers:

        supplier_name = (
            supplier.get(
                "name",
                "",
            )
        )

        suppliers.append(
            {
                "name": supplier_name,
                "documents": 0,
                "products": (
                    product_count_by_supplier.get(
                        supplier_name,
                        0,
                    )
                ),
                "offers": 0,
                "contacts": 0,
            }
        )

    suppliers.sort(
        key=lambda x: x["name"]
    )

    return suppliers