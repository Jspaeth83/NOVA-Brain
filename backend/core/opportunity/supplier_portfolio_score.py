class SupplierPortfolioScore:

    def calculate(
        self,
        portfolio,
    ):

        score = 0.0

        score += (
            portfolio.total_products
            * 5
        )

        score += (
            portfolio.total_potential_commission
            / 100
        )

        score += (
            portfolio.total_potential_revenue
            / 1000
        )

        return round(
            score,
            2,
        )