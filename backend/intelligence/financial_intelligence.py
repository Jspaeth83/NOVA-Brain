from backend.core.memory.business_fact_type import (
    BusinessFactType,
)


class FinancialIntelligence:

    def analyze(
        self,
        registry,
    ) -> dict:

        revenues = (
            registry.by_type(
                BusinessFactType.REVENUE.value
            )
        )

        commissions = (
            registry.by_type(
                BusinessFactType.COMMISSION.value
            )
        )

        objectives = (
            registry.by_type(
                BusinessFactType.OBJECTIVE.value
            )
        )

        total_revenue = sum(
            float(fact.value)
            for fact in revenues
        )

        total_commission = sum(
            float(fact.value)
            for fact in commissions
        )

        total_objective = sum(
            float(fact.value)
            for fact in objectives
        )

        achievement_rate = 0.0

        if total_objective > 0:

            achievement_rate = (
                total_revenue
                / total_objective
            ) * 100

        return {
            "total_revenue": (
                total_revenue
            ),
            "total_commission": (
                total_commission
            ),
            "total_objective": (
                total_objective
            ),
            "achievement_rate": (
                round(
                    achievement_rate,
                    2,
                )
            ),
        }