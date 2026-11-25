class SupplierGrowthProjection:

    def project(
        self,
        portfolio,
        score: float,
    ):

        revenue_gain = 0.0
        commission_gain = 0.0

        if score < 80:

            revenue_gain = (
                portfolio.total_potential_revenue
                * 0.50
            )

            commission_gain = (
                portfolio.total_potential_commission
                * 0.50
            )

        else:

            revenue_gain = (
                portfolio.total_potential_revenue
                * 0.10
            )

            commission_gain = (
                portfolio.total_potential_commission
                * 0.10
            )

        return {
            "revenue_gain": round(
                revenue_gain,
                2,
            ),
            "commission_gain": round(
                commission_gain,
                2,
            ),
        }