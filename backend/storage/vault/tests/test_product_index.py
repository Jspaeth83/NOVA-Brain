from backend.storage.vault.product_index import (
    ProductIndex,
)


def main():

    index = ProductIndex()

    results = (
        index.build_index()
    )

    print()
    print(
        "===== PRODUCT INDEX ====="
    )
    print()

    for (
        product,
        suppliers,
    ) in results.items():

        print(
            f"{product} : "
            f"{suppliers}"
        )

    print()


if __name__ == "__main__":
    main()