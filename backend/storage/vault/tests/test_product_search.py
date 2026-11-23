from backend.storage.vault.product_search import (
    ProductSearch,
)


def main():

    search = (
        ProductSearch()
    )

    results = search.search(
        "Saint-Pourçain"
    )

    print()
    print(
        "===== PRODUCT SEARCH ====="
    )
    print()

    for result in results:

        print(
            f"{result['supplier']} "
            f"-> "
            f"{result['product']}"
        )

    print()


if __name__ == "__main__":
    main()