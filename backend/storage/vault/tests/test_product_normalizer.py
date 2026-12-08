from backend.storage.vault.product_normalizer import (
    ProductNormalizer,
)


def main():

    normalizer = (
        ProductNormalizer()
    )

    results = (
        normalizer.normalize(
            [
                "Saint-Pourçain AOC",
                "Saint-Pourçain Blanc",
                "Saint-Pourçain Rosé",
                "Saint-Pourçain Rouge",
            ]
        )
    )

    print()
    print(
        "===== PRODUCT NORMALIZER ====="
    )
    print()

    for key, value in (
        results.items()
    ):

        print(
            f"{key} : {value}"
        )

    print()


if __name__ == "__main__":
    main()