from backend.core.memory.business_fact_type import (
    BusinessFactType,
)


class BusinessFactOpportunityBuilder:

    def build(
        self,
        registry,
    ) -> list:

        opportunities = []

        revenues = (
            registry.by_type(
                BusinessFactType.REVENUE.value
            )
        )

        objectives = (
            registry.by_type(
                BusinessFactType.OBJECTIVE.value
            )
        )

        commissions = (
            registry.by_type(
                BusinessFactType.COMMISSION.value
            )
        )

        for objective in objectives:

            objective_value = float(
                objective.value
            )

            current_revenue = sum(
                float(revenue.value)
                for revenue in revenues
            )

            if (
                current_revenue
                < objective_value
            ):
                gap = (
                    objective_value
                    - current_revenue
                )

                opportunities.append(
                    {
                        "type": (
                            "objective_gap"
                        ),
                        "priority": "high",
                        "value": gap,
                        "title": (
                            "Écart à l'objectif"
                        ),
                    }
                )

        for commission in commissions:

            opportunities.append(
                {
                    "type": (
                        "commission_tracking"
                    ),
                    "priority": "medium",
                    "value": commission.value,
                    "title": (
                        "Suivi commission"
                    ),
                }
            )

        return opportunities