from pathlib import Path

from backend.core.memory.business_entity_pipeline import (
    BusinessEntityPipeline,
)

from backend.core.memory.product_entity_pipeline import (
    ProductEntityPipeline,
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

    EXCEL_EXTENSIONS = (
        ".xlsx",
        ".xlsm",
    )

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

        self.excel_errors = []

    def _load_excel(
        self,
        memory: BusinessMemory,
        documents,
    ) -> None:

        for document in documents:

            extension = (
                document.record.extension
                or ""
            ).lower()

            if extension not in (
                self.EXCEL_EXTENSIONS
            ):
                continue

            path = Path(
                document.record.path
            )

            if not path.exists():
                continue

            builder = ExcelMemoryBuilder(
                str(path)
            )

            if not builder.supports():
                continue

            excel_memory = builder.build()

            self.excel_errors.extend(
                builder.errors
            )

            added = memory.add_sales(
                excel_memory.sales
            )

            for client in excel_memory.clients:
                memory.add_client(client)

            for supplier in (
                excel_memory.suppliers
            ):
                memory.add_supplier(supplier)

            print(
                "[EXCEL]",
                path.name,
                "|",
                f"lignes={added}",
                "|",
                f"CA={excel_memory.total_revenue}",
                "|",
                "commissions=",
                excel_memory.total_commission,
            )

        memory.recompute_totals()

    def build(
        self,
    ) -> BusinessMemory:

        self.excel_errors = []

        documents = (
            self.document_engine
            .analyze_directory(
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

        memory = (
            self.memory_populator.populate(
                memory,
                entity_registry,
            )
        )

        #
        # Classeurs metier : ventes reelles
        #

        self._load_excel(
            memory,
            documents,
        )

        #
        # Business facts (documents non Excel)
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
                    "supplier": (
                        product.supplier
                    ),
                    "name": product.name,
                    "ean": product.ean,
                    "price": product.price,
                    "packaging": (
                        product.packaging
                    ),
                    "source_document": (
                        product
                        .source_document
                    ),
                }
            )

        memory.recompute_totals()

        return memory
