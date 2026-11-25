from backend.core.memory.business_memory import (
    BusinessMemory,
)


class OpportunityMemoryPopulator:

    def populate(
        self,
        memory: BusinessMemory,
    ) -> BusinessMemory:

        for product in memory.products:

            price = float(
                product.get(
                    "price",
                    0,
                )
            )

            if price <= 0:
                continue

            memory.add_opportunity(
                {
                    "client": "PROSPECT",
                    "supplier": product.get(
                        "supplier",
                        "",
                    ),
                    "product": product.get(
                        "name",
                        "",
                    ),
                    "revenue": price * 100,
                    "commission": price * 15,
                }
            )

        return memory