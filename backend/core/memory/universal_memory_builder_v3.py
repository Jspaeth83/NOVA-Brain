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

from backend.core.memory.entity_registry import (
    EntityRegistry,
)

from backend.core.memory.referential_reader import (
    ReferentialReader,
)

from backend.core.memory.portfolio import (
    Portfolio,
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

        self.referential_errors = []

        self.aliases_declared = 0

        self.merged = []

        self.pending_merges = []

        self.portfolio = Portfolio(vault_path)

    #
    # --------------------------------------------------
    # Referentiel de rapprochement
    #

    def _build_registry(self, documents):

        registry = EntityRegistry()

        self.referential_errors = []

        self.aliases_declared = 0

        seen = set()

        for document in documents:

            extension = (
                document.record.extension
                or ""
            ).lower()

            if extension not in (
                self.EXCEL_EXTENSIONS
            ):
                continue

            path = str(
                document.record.path
            )

            if path in seen:
                continue

            seen.add(path)

            reader = ReferentialReader(path)

            self.aliases_declared += (
                reader.load(registry)
            )

            self.referential_errors.extend(
                reader.errors
            )

        return registry

    def _apply_registry(
        self,
        memory: BusinessMemory,
        registry: EntityRegistry,
    ) -> None:

        if not memory.sales:
            return

        names = []

        for sale in memory.sales:

            if sale.client:
                names.append(sale.client)

            if sale.supplier:
                names.append(sale.supplier)

        mapping, pending = registry.resolve_all(
            names
        )

        self.pending_merges = pending

        merged = {}

        for sale in memory.sales:

            original_client = sale.client

            original_supplier = sale.supplier

            if original_client:

                sale.client = mapping.get(
                    original_client,
                    original_client,
                )

            if original_supplier:

                sale.supplier = mapping.get(
                    original_supplier,
                    original_supplier,
                )

            if (
                sale.client
                and sale.client != original_client
            ):

                merged[
                    original_client
                ] = sale.client

            if (
                sale.supplier
                and sale.supplier != original_supplier
            ):

                merged[
                    original_supplier
                ] = sale.supplier

        self.merged = [
            {
                "alias": alias,
                "canonical": canonical,
            }
            for alias, canonical in (
                sorted(merged.items())
            )
        ]

        self._rebuild_referentials(memory)

    def _rebuild_referentials(
        self,
        memory: BusinessMemory,
    ) -> None:

        clients = []

        seen_clients = set()

        for item in memory.clients:

            name = item.get("name", "")

            if not name:
                continue

            if name in seen_clients:
                continue

            seen_clients.add(name)

            clients.append(item)

        suppliers = []

        seen_suppliers = set()

        for item in memory.suppliers:

            name = item.get("name", "")

            if not name:
                continue

            if name in seen_suppliers:
                continue

            seen_suppliers.add(name)

            suppliers.append(item)

        memory.clients = clients

        memory.suppliers = suppliers

        memory.recompute_totals()

    #
    # --------------------------------------------------
    # Excel metier
    #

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

        registry = self._build_registry(
            documents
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

        self._load_excel(
            memory,
            documents,
        )

        self._apply_registry(
            memory,
            registry,
        )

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
