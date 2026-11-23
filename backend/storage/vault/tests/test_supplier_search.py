from backend.storage.vault.supplier_search import (
    SupplierSearch,
)


def main():

    search = (
        SupplierSearch()
    )

    products = (
        search.find_products(
            "GSA"
        )
    )

    print()
    print(
        "===== SUPPLIER SEARCH ====="
    )
    print()

    for product in (
        products
    ):

        print(
            product
        )

    print()


if __name__ == "__main__":
    main()