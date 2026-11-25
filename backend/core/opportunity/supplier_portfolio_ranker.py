class SupplierPortfolioRanker:

    def rank(
        self,
        portfolios,
    ):

        return sorted(
            portfolios,
            key=lambda p: (
                p.total_potential_commission,
                p.total_potential_revenue,
            ),
            reverse=True,
        )