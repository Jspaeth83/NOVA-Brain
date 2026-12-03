from backend.core.memory.business_entity_pipeline import (
    BusinessEntityPipeline,
)

from backend.core.memory.product_entity_pipeline import (
    ProductEntityPipeline,
)

from backend.core.memory.product_opportunity_builder import (
    ProductOpportunityBuilder,
)

from backend.core.memory.opportunity_memory_injector import (
    OpportunityMemoryInjector,
)

from backend.core.memory.business_memory import (
    BusinessMemory,
)

from backend.core.memory.business_memory_populator import (
    BusinessMemoryPopulator,
)

from backend.core.memory.business_fact_engine import (
    BusinessFactEngine,
)

from backend.core.memory.business_fact_pipeline import (
    BusinessFactPipeline,
)

from backend.core.memory.business_fact_opportunity_engine import (
    BusinessFactOpportunityEngine,
)

from backend.core.memory.excel_memory_builder import (
    ExcelMemoryBuilder,
)

from backend.storage.documents.document_intelligence_engine import (
    DocumentIntelligenceEngine,
)


class UniversalMemoryBuilderV3:

    def __init__(
        self,
        vault_path: str,
    ):

        self.vault_path = vault_path

        self.document_engine = (
            DocumentIntelligenceEngine()
        )

        self.entity_pipeline = (
            BusinessEntityPipeline()
        )

        self.product_pipeline = (
            ProductEntityPipeline()
        )

        self.memory_populator = (
            BusinessMemoryPopulator()
        )

        self.business_fact_engine = (
            BusinessFactEngine()
        )

        self.business_fact_pipeline = (
            BusinessFactPipeline()
        )

        self.business_fact_opportunity_engine = (
            BusinessFactOpportunityEngine()
        )

        self.opportunity_builder = (
            ProductOpportunityBuilder()
        )

        self.opportunity_injector = (
            OpportunityMemoryInjector()
        )

    def build(
        self,
    ) -> BusinessMemory:

        documents = (
            self.document_engine.analyze_directory(
                self.vault_path
            )
        )

        entity_registry = (
            self.entity_pipeline.process(
                documents
            )
        )

        product_registry = (
            self.product_pipeline.process(
                documents
            )
        )

        memory = BusinessMemory()

        #
        # Entités métier classiques
        #

        memory = (
            self.memory_populator.populate(
                memory,
                entity_registry,
            )
        )

        #
        # Excel métier
        #

        for document in documents:

            extension = (
                document.record.extension
                or ""
            ).lower()

            if extension not in (
                ".xlsx",
                ".xlsm",
            ):
                continue

            try:

                print(
                    f"[EXCEL] Analyse : {document.record.path}"
                )

                excel_memory = (
                    ExcelMemoryBuilder(
                        document.record.path
                    ).build()
                )

                print(
                    "[EXCEL] Clients :",
                    len(
                        excel_memory.clients
                    ),
                )

                print(
                    "[EXCEL] Fournisseurs :",
                    len(
                        excel_memory.suppliers
                    ),
                )

                print(
                    "[EXCEL] CA :",
                    excel_memory.total_revenue,
                )

                print(
                    "[EXCEL] Commission :",
                    excel_memory.total_commission,
                )

                for client in (
                    excel_memory.clients
                ):

                    memory.add_client(
                        client
                    )

                for supplier in (
                    excel_memory.suppliers
                ):

                    memory.add_supplier(
                        supplier
                    )

                memory.total_revenue = max(
                    memory.total_revenue,
                    excel_memory.total_revenue,
                )

                memory.total_commission = max(
                    memory.total_commission,
                    excel_memory.total_commission,
                )

            except Exception as e:

                print(
                    "[EXCEL BUILDER ERROR]",
                    document.record.path,
                )

                print(str(e))

        #
        # Business facts
        #

        memory = (
            self.business_fact_engine.process(
                documents,
                memory,
            )
        )

        fact_registry = (
            self.business_fact_pipeline.process(
                documents
            )
        )

        memory = (
            self.business_fact_opportunity_engine.generate(
                fact_registry,
                memory,
            )
        )

        #
        # Produits
        #

        for product in (
            product_registry.all()
        ):

            memory.add_product(
                {
                    "supplier": product.supplier,
                    "name": product.name,
                    "ean": product.ean,
                    "price": product.price,
                    "packaging": product.packaging,
                    "source_document": (
                        product.source_document
                    ),
                }
            )

        opportunities = (
            self.opportunity_builder.build(
                memory.products
            )
        )

        memory = (
            self.opportunity_injector.inject(
                memory,
                opportunities,
            )
        )

        return memory