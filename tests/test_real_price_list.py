from pathlib import Path

from backend.core.memory.product_entity_extractor import (
    ProductEntityExtractor,
)


def main():

    file_path = Path(
        "tests/demo_price_list.txt"
    )

    text = file_path.read_text(
        encoding="utf-8"
    )

    extractor = (
        ProductEntityExtractor()
    )

    products = extractor.extract(
        text,
        "demo_price_list.txt",
    )

    print()
    print(
        "===== NOVA REAL TEST ====="
    )
    print()

    print(
        f"Products found : {len(products)}"
    )

    print()

    for product in products:

        print(
            f"Supplier     : {product.supplier}"
        )

        print(
            f"Name         : {product.name}"
        )

        print(
            f"EAN          : {product.ean}"
        )

        print(
            f"Packaging    : {product.packaging}"
        )

        print(
            f"Price        : {product.price}"
        )

        print(
            f"Confidence   : {product.confidence}"
        )

        print(
            "-" * 40
        )

    print()


if __name__ == "__main__":
    main()