from backend.storage.vault.supplier_card_builder import (
    SupplierCardBuilder,
)


def main():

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

    print()
    print(
        "===== SUPPLIER CARD ====="
    )
    print()

    for key, value in (
        card.items()
    ):

        print(
            f"{key} : {value}"
        )

    print()


if __name__ == "__main__":
    main()