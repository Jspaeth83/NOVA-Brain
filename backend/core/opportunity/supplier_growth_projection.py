import math


class SupplierGrowthProjection:

    def project(
        self,
        portfolio,
        revenue_growth_rate: float | None = None,
        commission_growth_rate: float | None = None,
    ):
        def project_value(value, rate):
            if rate is None:
                return None
            if not math.isfinite(rate) or rate < 0:
                raise ValueError("Growth rates must be finite and non-negative.")
            return round(value * rate, 2)

        return {
            "revenue_gain": project_value(
                portfolio.total_potential_revenue,
                revenue_growth_rate,
            ),
            "commission_gain": project_value(
                portfolio.total_potential_commission,
                commission_growth_rate,
            ),
        }