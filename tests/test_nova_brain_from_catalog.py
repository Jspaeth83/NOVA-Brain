from pathlib import Path

from backend.core.brain.nova_brain import (
    NovaBrain,
)

from backend.core.memory.business_memory import (
    BusinessMemory,
)

from backend.core.memory.product_entity_extractor import (
    ProductEntityExtractor,
)

from backend.core.memory.product_opportunity_builder import (
    ProductOpportunityBuilder,
)

from backend.core.memory.opportunity_memory_injector import (
    OpportunityMemoryInjector,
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

    opportunities = (
        ProductOpportunityBuilder()
        .build(memory.products)
    )

    memory = (
        OpportunityMemoryInjector()
        .inject(
            memory,
            opportunities,
        )
    )

    brain = NovaBrain()

    result = brain.analyze(
        memory
    )

    print()
    print(
        "===== NOVA BRAIN ====="
    )
    print()

    print(result)

    print()


if __name__ == "__main__":
    main()