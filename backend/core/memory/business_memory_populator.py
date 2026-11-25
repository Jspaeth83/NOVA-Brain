from backend.core.memory.business_entity_type import (
    BusinessEntityType,
)
from backend.core.memory.business_memory import (
    BusinessMemory,
)


class BusinessMemoryPopulator:

    def populate(
        self,
        memory: BusinessMemory,
        registry,
    ) -> BusinessMemory:

        for entity in registry.entities:

            if (
                entity.entity_type
                == BusinessEntityType.SUPPLIER.value
            ):
                memory.add_supplier(
                    {
                        "name": entity.name,
                    }
                )

            elif (
                entity.entity_type
                == BusinessEntityType.CUSTOMER.value
            ):
                memory.add_client(
                    {
                        "name": entity.name,
                    }
                )

            elif (
                entity.entity_type
                == BusinessEntityType.PRODUCT.value
            ):
                memory.add_product(
                    {
                        "name": entity.name,
                    }
                )

            elif (
                entity.entity_type
                == BusinessEntityType.CONTRACT.value
            ):
                memory.add_contract(
                    {
                        "name": entity.name,
                    }
                )

            elif (
                entity.entity_type
                == BusinessEntityType.ORDER.value
            ):
                memory.add_order(
                    {
                        "name": entity.name,
                    }
                )

        return memory