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

        suppliers = set()
        customers = set()
        products = set()
        contracts = set()
        orders = set()

        for entity in registry.entities:

            entity_type = (
                entity.entity_type
            )

            entity_name = (
                entity.name or ""
            ).strip()

            if not entity_name:
                continue

            source_path = (
                entity.metadata.get(
                    "source_path",
                    "",
                )
            ).lower()

            is_archived = (
                "archive"
                in source_path
            )

            #
            # IMPORTANT
            # on ignore totalement
            # les entités documentaires
            #

            extension = (
                entity.metadata.get(
                    "extension",
                    "",
                )
                .lower()
            )

            if extension in (
                ".xlsx",
                ".xlsm",
            ):
                continue

            if (
                entity_type
                == BusinessEntityType.SUPPLIER.value
            ):

                if is_archived:
                    continue

                if (
                    entity_name
                    in suppliers
                ):
                    continue

                suppliers.add(
                    entity_name
                )

                memory.add_supplier(
                    {
                        "name": entity_name,
                    }
                )

            elif (
                entity_type
                == BusinessEntityType.CUSTOMER.value
            ):

                if is_archived:
                    continue

                if (
                    entity_name
                    in customers
                ):
                    continue

                customers.add(
                    entity_name
                )

                memory.add_client(
                    {
                        "name": entity_name,
                    }
                )

            elif (
                entity_type
                == BusinessEntityType.PRODUCT.value
            ):

                if is_archived:
                    continue

                if (
                    entity_name
                    in products
                ):
                    continue

                products.add(
                    entity_name
                )

                memory.add_product(
                    {
                        "name": entity_name,
                    }
                )

            elif (
                entity_type
                == BusinessEntityType.CONTRACT.value
            ):

                if (
                    entity_name
                    in contracts
                ):
                    continue

                contracts.add(
                    entity_name
                )

                memory.add_contract(
                    {
                        "name": entity_name,
                    }
                )

            elif (
                entity_type
                == BusinessEntityType.ORDER.value
            ):

                if (
                    entity_name
                    in orders
                ):
                    continue

                orders.add(
                    entity_name
                )

                memory.add_order(
                    {
                        "name": entity_name,
                    }
                )

        return memory