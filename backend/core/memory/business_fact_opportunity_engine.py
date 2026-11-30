from backend.core.memory.business_fact_opportunity_builder import (
    BusinessFactOpportunityBuilder,
)


class BusinessFactOpportunityEngine:

    def __init__(
        self,
    ):
        self.builder = (
            BusinessFactOpportunityBuilder()
        )

    def generate(
        self,
        registry,
        memory,
    ):

        opportunities = (
            self.builder.build(
                registry
            )
        )

        for opportunity in opportunities:

            memory.add_opportunity(
                opportunity
            )

        return memory