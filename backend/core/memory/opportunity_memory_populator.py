from backend.core.memory.business_memory import (
    BusinessMemory,
)


class OpportunityMemoryPopulator:

    def populate(
        self,
        memory: BusinessMemory,
    ) -> BusinessMemory:

        for product in memory.products:

            memory.add_opportunity(
                {
                    "client": None,
                    "supplier": product.get(
                        "supplier",
                        "",
                    ),
                    "product": product.get(
                        "name",
                        "",
                    ),
                    "source_document": product.get(
                        "source_document",
                        "",
                    ),
                    "type": "PRODUCT_DISCOVERED",
                }
            )

        return memory