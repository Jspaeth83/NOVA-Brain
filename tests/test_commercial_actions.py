from pathlib import Path

from backend.core.memory.product_entity_extractor import (
    ProductEntityExtractor,
)

from backend.core.memory.product_opportunity_builder import (
    ProductOpportunityBuilder,
)

from backend.core.opportunity.commercial_action_builder import (
    CommercialActionBuilder,
)


def main():

    file_path = Path(
        "tests/demo_vault/demo_price_list.txt"
    )

    text = file_path.read_text(
        encoding="utf-8"
    )

    products = (
        ProductEntityExtractor()
        .extract(
            text,
            "demo_price_list.txt",
        )
    )

    product_dicts = []

    for product in products:

        product_dicts.append(
            {
                "supplier": product.supplier,
                "name": product.name,
                "price": product.price,
            }
        )

    opportunities = (
        ProductOpportunityBuilder()
        .build(
            product_dicts
        )
    )

    actions = (
        CommercialActionBuilder()
        .build(
            opportunities
        )
    )

    print()
    print(
        "===== COMMERCIAL ACTIONS ====="
    )
    print()

    for action in actions:

        print(
            f"Supplier : "
            f"{action['supplier']}"
        )

        print(
            f"Product : "
            f"{action['product']}"
        )

        print(
            f"Channel : "
            f"{action['target_channel']}"
        )

        print(
            f"Revenue : "
            f"{action['potential_revenue']}"
        )

        print(
            f"Commission : "
            f"{action['potential_commission']}"
        )

        print(
            f"Argument : "
            f"{action['sales_argument']}"
        )

        print(
            "-" * 60
        )

    print()


if __name__ == "__main__":
    main()