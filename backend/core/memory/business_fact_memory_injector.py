from backend.core.memory.business_fact_type import (
    BusinessFactType,
)

from backend.core.memory.business_memory import (
    BusinessMemory,
)


class BusinessFactMemoryInjector:

    def inject(
        self,
        memory: BusinessMemory,
        registry,
    ) -> BusinessMemory:

        for fact in registry.all():

            if (
                fact.fact_type
                == BusinessFactType.REVENUE.value
            ):

                value = float(
                    fact.value
                )

                if (
                    value >
                    memory.total_revenue
                ):
                    memory.total_revenue = (
                        value
                    )

            elif (
                fact.fact_type
                == BusinessFactType.COMMISSION.value
            ):

                value = float(
                    fact.value
                )

                if (
                    value >
                    memory.total_commission
                ):
                    memory.total_commission = (
                        value
                    )

            elif (
                fact.fact_type
                == BusinessFactType.OBJECTIVE.value
            ):

                memory.add_objective(
                    {
                        "value": fact.value,
                        "source_document":
                            fact.source_document,
                        "confidence":
                            fact.confidence,
                    }
                )

            elif (
                fact.fact_type
                == BusinessFactType.ORDER.value
            ):

                memory.add_order(
                    {
                        "value": fact.value,
                        "source_document":
                            fact.source_document,
                    }
                )

            elif (
                fact.fact_type
                == BusinessFactType.INVOICE.value
            ):

                memory.add_invoice(
                    {
                        "value": fact.value,
                        "source_document":
                            fact.source_document,
                    }
                )

            elif (
                fact.fact_type
                == BusinessFactType.CONTRACT.value
            ):

                memory.add_contract(
                    {
                        "value": fact.value,
                        "source_document":
                            fact.source_document,
                    }
                )

            #
            # IMPORTANT
            # Les clients et fournisseurs
            # viennent désormais du
            # ExcelMemoryBuilder.
            #
            # On évite le double comptage.
            #

            elif (
                fact.fact_type
                == BusinessFactType.CLIENT.value
            ):

                continue

            elif (
                fact.fact_type
                == BusinessFactType.SUPPLIER.value
            ):

                continue

            elif (
                fact.fact_type
                == BusinessFactType.PRODUCT.value
            ):

                memory.add_product(
                    {
                        "name": fact.value,
                        "source_document":
                            fact.source_document,
                    }
                )

        return memory