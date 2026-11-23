from backend.storage.vault.product_card_builder import (
    ProductCardBuilder,
)


def main():

    builder = (
        ProductCardBuilder()
    )

    card = (
        builder.build(
            product_name=(
                "Saint-Pourçain Blanc"
            ),
            supplier_name="GSA",
        )
    )

    print()
    print(
        "===== PRODUCT CARD ====="
    )
    print()

    for (
        key,
        value,
    ) in card.items():

        print(
            f"{key} : {value}"
        )

    print()


if __name__ == "__main__":
    main()