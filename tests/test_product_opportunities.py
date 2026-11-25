from pathlib import Path

from backend.core.memory.business_memory import (
    BusinessMemory,
)

from backend.core.memory.product_entity_extractor import (
    ProductEntityExtractor,
)

from backend.core.memory.product_opportunity_builder import (
    ProductOpportunityBuilder,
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
            }
        )

    builder = (
        ProductOpportunityBuilder()
    )

    opportunities = (
        builder.build(
            memory.products
        )
    )

    print()
    print(
        "===== PRODUCT OPPORTUNITIES ====="
    )
    print()

    print(
        f"Opportunities : {len(opportunities)}"
    )

    print()

    for opportunity in opportunities:

        print(
            opportunity
        )

    print()


if __name__ == "__main__":
    main()