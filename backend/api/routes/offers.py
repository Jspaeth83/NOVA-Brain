from fastapi import APIRouter

from backend.core.memory.universal_memory_builder_v3 import (
    UniversalMemoryBuilderV3,
)

router = APIRouter()

VAULT_PATH = "vault"


@router.get("/offers")
def get_offers():

    memory = (
        UniversalMemoryBuilderV3(
            VAULT_PATH
        ).build()
    )

    offers = []

    for product in memory.products:

        offers.append(
            {
                "supplier": product.get(
                    "supplier",
                    "",
                ),
                "product": product.get(
                    "name",
                    "",
                ),
                "ean13": product.get(
                    "ean",
                    "",
                ),
                "price": product.get(
                    "price",
                    0,
                ),
                "currency": "EUR",
                "status": "active",
            }
        )

    return offers