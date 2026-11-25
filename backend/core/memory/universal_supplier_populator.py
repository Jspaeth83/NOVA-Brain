from backend.core.memory.business_memory import (
    BusinessMemory,
)


class UniversalSupplierPopulator:

    def populate(
        self,
        memory: BusinessMemory,
        suppliers: list[str],
    ) -> BusinessMemory:

        for supplier in suppliers:

            memory.add_supplier(
                {
                    "name": supplier,
                }
            )

        return memory