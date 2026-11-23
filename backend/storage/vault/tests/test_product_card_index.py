from backend.storage.vault.product_card_index import (
    ProductCardIndex,
)


def main():

    index = (
        ProductCardIndex()
    )

    print()
    print(
        "===== PRODUCT CARD INDEX ====="
    )
    print()

    print(
        f"Count : "
        f"{index.count_products()}"
    )

    print()

    for product in (
        index.get_product_names()
    ):

        print(
            product
        )

    print()


if __name__ == "__main__":
    main()