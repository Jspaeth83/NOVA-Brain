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

from backend.core.opportunity.supplier_portfolio_builder import (
    SupplierPortfolioBuilder,
)

from backend.core.opportunity.supplier_portfolio_ranker import (
    SupplierPortfolioRanker,
)

from backend.core.opportunity.supplier_priority_explainer import (
    SupplierPriorityExplainer,
)

from backend.core.opportunity.supplier_portfolio_score import (
    SupplierPortfolioScore,
)

from backend.core.opportunity.supplier_strategy_classifier import (
    SupplierStrategyClassifier,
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

    portfolios = (
        SupplierPortfolioBuilder()
        .build(
            actions
        )
    )

    portfolios = (
        SupplierPortfolioRanker()
        .rank(
            portfolios
        )
    )

    scorer = (
        SupplierPortfolioScore()
    )

    classifier = (
        SupplierStrategyClassifier()
    )

    explainer = (
        SupplierPriorityExplainer()
    )

    print()
    print(
        "===== SUPPLIER PORTFOLIO ====="
    )
    print()

    for portfolio in portfolios:

        score = (
            scorer.calculate(
                portfolio
            )
        )

        strategy = (
            classifier.classify(
                score
            )
        )

        print(
            f"Supplier : "
            f"{portfolio.supplier_name}"
        )

        print(
            f"Score : {score}"
        )

        print(
            f"Strategy : {strategy}"
        )

        print(
            explainer.explain(
                portfolio
            )
        )

        print(
            "-" * 60
        )

    print()


if __name__ == "__main__":
    main()