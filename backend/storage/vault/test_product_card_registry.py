from backend.storage.vault.product_card_builder import (
    ProductCardBuilder,
)
from backend.storage.vault.product_card_registry import (
    ProductCardRegistry,
)


def main():

    builder = (
        ProductCardBuilder()
    )

    registry = (
        ProductCardRegistry()
    )

    card = (
        builder.build(
            "Saint-Pourçain Blanc",
            "GSA",
        )
    )

    registry.save_card(
        card
    )

    result = (
        registry.get_card(
            "Saint-Pourçain Blanc"
        )
    )

    print()
    print(
        "===== PRODUCT CARD REGISTRY ====="
    )
    print()

    for (
        key,
        value,
    ) in result.items():

        print(
            f"{key} : {value}"
        )

    print()


if __name__ == "__main__":
    main()