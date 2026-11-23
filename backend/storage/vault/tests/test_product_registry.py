from backend.storage.vault.product_registry import (
    ProductRegistry,
)


def main():

    registry = (
        ProductRegistry()
    )

    registry.register_products(
        "GSA",
        [
            "Saint-Pourçain Blanc",
            "Saint-Pourçain Rosé",
            "Saint-Pourçain Rouge",
        ],
    )

    products = (
        registry.get_products(
            "GSA"
        )
    )

    print()
    print(
        "===== PRODUCT REGISTRY ====="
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