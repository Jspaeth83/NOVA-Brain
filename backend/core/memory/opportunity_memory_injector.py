from backend.core.memory.business_memory import (
    BusinessMemory,
)


class OpportunityMemoryInjector:

    def inject(
        self,
        memory: BusinessMemory,
        opportunities,
    ) -> BusinessMemory:

        for opportunity in opportunities:

            memory.add_opportunity(
                opportunity
            )

        return memory