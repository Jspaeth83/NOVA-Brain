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

        name = product.get("name")

        if not name:
            continue

        try:

            price = float(
                product.get("price")
            )

        except (TypeError, ValueError):

            continue

        if price <= 0:
            continue

        offers.append(
            {
                "supplier": product.get(
                    "supplier",
                    "",
                ),
                "product": name,
                "ean13": product.get(
                    "ean",
                    "",
                ),
                "price": round(price, 2),
                "currency": "EUR",
                "status": "detectee",
            }
        )

    offers.sort(
        key=lambda item: item["price"]
    )

    return offers
