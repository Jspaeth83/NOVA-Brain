from backend.storage.vault.supplier_card_builder import (
    SupplierCardBuilder,
)
from backend.storage.vault.supplier_card_registry import (
    SupplierCardRegistry,
)


def main():

    registry = (
        SupplierCardRegistry()
    )

    builder = (
        SupplierCardBuilder()
    )

    aggregated = {
        "supplier_name": "GSA",
        "emails": [
            "arnaud.pierre@gsa88.fr",
            "david.vaxelaire@gsa88.fr",
        ],
        "years": [
            "2025",
            "2026",
        ],
        "products": [
            "Saint-Pourçain Blanc",
            "Saint-Pourçain Rosé",
            "Saint-Pourçain Rouge",
        ],
        "documents": 2,
    }

    card = builder.build(
        aggregated
    )

    registry.save_card(
        "GSA",
        card,
    )

    supplier_card = (
        registry.get_card(
            "GSA"
        )
    )

    print()
    print(
        "===== SUPPLIER CARD REGISTRY ====="
    )
    print()

    for (
        key,
        value,
    ) in (
        supplier_card.items()
    ):

        print(
            f"{key} : {value}"
        )

    print()


if __name__ == "__main__":
    main()