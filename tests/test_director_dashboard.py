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

from backend.core.opportunity.supplier_portfolio_score import (
    SupplierPortfolioScore,
)

from backend.core.opportunity.supplier_strategy_classifier import (
    SupplierStrategyClassifier,
)

from backend.core.opportunity.supplier_priority_explainer import (
    SupplierPriorityExplainer,
)

from backend.core.opportunity.supplier_growth_advisor import (
    SupplierGrowthAdvisor,
)

from backend.core.opportunity.supplier_action_plan import (
    SupplierActionPlan,
)


TARGET_SCORE = 80.0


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

    advisor = (
        SupplierGrowthAdvisor()
    )

    planner = (
        SupplierActionPlan()
    )

    print()
    print(
        "=" * 70
    )
    print(
        "=========== NOVA DIRECTOR DASHBOARD ==========="
    )
    print(
        "=" * 70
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

        growth_actions = (
            advisor.advise(
                portfolio,
                score,
            )
        )

        operational_actions = (
            planner.build(
                portfolio,
                score,
                strategy,
            )
        )

        gap = round(
            max(
                0,
                TARGET_SCORE - score,
            ),
            2,
        )

        print(
            f"SUPPLIER : "
            f"{portfolio.supplier_name}"
        )

        print(
            f"STRATEGY : "
            f"{strategy}"
        )

        print(
            f"SCORE : "
            f"{score}"
        )

        print(
            f"TARGET SCORE : "
            f"{TARGET_SCORE}"
        )

        print(
            f"GAP TO TARGET : "
            f"{gap}"
        )

        print()

        print(
            "PORTFOLIO"
        )

        print(
            explainer.explain(
                portfolio
            )
        )

        print()

        print(
            "GROWTH ADVISOR"
        )

        for action in growth_actions:

            print(
                f"- {action}"
            )

        print()

        print(
            "ACTION PLAN"
        )

        for action in operational_actions:

            print(
                f"- {action}"
            )

        print()

        print(
            "=" * 70
        )

    print()


if __name__ == "__main__":
    main()