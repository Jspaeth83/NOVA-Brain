from backend.storage.vault.product_card_search import (
    ProductCardSearch,
)


def main():

    search = (
        ProductCardSearch()
    )

    result = search.find(
        "Saint-Pourçain Blanc"
    )

    print()
    print(
        "===== PRODUCT CARD SEARCH ====="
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