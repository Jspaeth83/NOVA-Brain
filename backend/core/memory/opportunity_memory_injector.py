from backend.core.memory.business_memory import (
    BusinessMemory,
)


class OpportunityMemoryInjector:

    def inject(
        self,
        memory: BusinessMemory,
        opportunities,
    ) -> BusinessMemory:

        total_revenue = 0.0
        total_commission = 0.0

        for opportunity in opportunities:

            revenue = float(
                opportunity.get(
                    "revenue",
                    0,
                )
            )

            commission = float(
                opportunity.get(
                    "commission",
                    0,
                )
            )

            total_revenue += revenue
            total_commission += commission

            memory.add_opportunity(
                opportunity
            )

        memory.update_totals(
            revenue=total_revenue,
            commission=total_commission,
        )

        return memory