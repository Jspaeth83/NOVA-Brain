from backend.core.memory.business_memory import (
    BusinessMemory,
)

from backend.core.memory.document_entity_registry import (
    DocumentEntityRegistry,
)


class UniversalMemoryPopulator:

    def populate(
        self,
        memory: BusinessMemory,
        registry: DocumentEntityRegistry,
    ) -> BusinessMemory:

        for client in registry.clients:

            memory.add_client(
                {
                    "name": client,
                }
            )

        for supplier in registry.suppliers:

            memory.add_supplier(
                {
                    "name": supplier,
                }
            )

        for product in registry.products:

            memory.add_product(
                {
                    "name": product,
                }
            )

        for contract in registry.contracts:

            memory.add_contract(
                {
                    "name": contract,
                }
            )

        for order in registry.orders:

            memory.add_order(
                {
                    "name": order,
                }
            )

        for invoice in registry.invoices:

            memory.add_invoice(
                {
                    "name": invoice,
                }
            )

        for territory in registry.territories:

            memory.add_territory(
                {
                    "name": territory,
                }
            )

        return memory