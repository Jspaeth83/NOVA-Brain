from backend.core.opportunity.supplier_portfolio import (
    SupplierPortfolio,
)


class SupplierPortfolioBuilder:

    def build(
        self,
        actions,
    ):

        portfolios = {}

        for action in actions:

            supplier = action.get(
                "supplier",
                "",
            )

            if not supplier:
                continue

            if supplier not in portfolios:

                portfolios[supplier] = (
                    SupplierPortfolio(
                        supplier_name=supplier
                    )
                )

            portfolio = (
                portfolios[supplier]
            )

            product = action.get(
                "product",
                "",
            )

            if (
                product
                and product
                not in portfolio.products
            ):

                portfolio.products.append(
                    product
                )

            portfolio.total_potential_revenue += (
                action.get(
                    "potential_revenue",
                    0,
                )
            )

            portfolio.total_potential_commission += (
                action.get(
                    "potential_commission",
                    0,
                )
            )

        for portfolio in (
            portfolios.values()
        ):

            portfolio.total_products = (
                len(
                    portfolio.products
                )
            )

        return list(
            portfolios.values()
        )