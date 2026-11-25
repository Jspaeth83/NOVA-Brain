from pathlib import Path

from backend.core.memory.business_memory import (
    BusinessMemory,
)

from backend.core.memory.product_entity_extractor import (
    ProductEntityExtractor,
)


def main():

    file_path = Path(
        "tests/demo_vault/demo_price_list.txt"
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

    memory = BusinessMemory()

    for product in products:

        memory.add_product(
            {
                "supplier": product.supplier,
                "name": product.name,
                "ean": product.ean,
                "price": product.price,
                "packaging": product.packaging,
                "source_document": (
                    product.source_document
                ),
            }
        )

    print()
    print(
        "===== BUSINESS MEMORY PRODUCTS ====="
    )
    print()

    print(
        f"Products : {len(memory.products)}"
    )

    print()

    for product in memory.products:

        print(product)

    print()


if __name__ == "__main__":
    main()