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

from backend.core.memory.entity_registry import (
    EntityRegistry,
)

from backend.core.memory.referential_reader import (
    ReferentialReader,
)

from backend.core.memory.portfolio import (
    Portfolio,
)

from backend.core.memory.cached_document_reader import (
    CachedDocumentReader,
)

from backend.core.storage.workspace import (
    Workspace,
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
        vault_path: str = "",
    ):

        #
        # Le dossier des donnees vient de l'espace de travail :
        # l'utilisateur n'a aucun chemin a fournir.
        #

        self.workspace = Workspace.current()

        self.vault_path = (
            vault_path
            or str(
                self.workspace.documents()
            )
        )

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

        self.registry = EntityRegistry()

        #
        # Le lecteur est enveloppe : il ne relit que les
        # documents nouveaux ou modifies, et sert les autres
        # depuis le cache par document.
        #

        self.reader = CachedDocumentReader()

        self.excel_errors = []

        self.referential_errors = []

        self.aliases_declared = 0

        self.merged = []

        self.pending_merges = []

        self.documents_read = []

        self.sheets_skipped = []

        self.reference_sheet = ""

        self.portfolio = Portfolio(
            str(self.workspace.root())
        )

    #
    # --------------------------------------------------
    # Referentiel de rapprochement

    def _load_referential(self, documents) -> None:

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
                reader.load(self.registry)
            )

            self.referential_errors.extend(
                reader.errors
            )

    #
    # --------------------------------------------------
    # Listes clients et fournisseurs

    def _rebuild_referentials(
        self,
        memory: BusinessMemory,
    ) -> None:

        known_clients = {
            name
            for name in (
                item.get("name", "")
                for item in memory.clients
            )
            if name
        }

        known_suppliers = {
            name
            for name in (
                item.get("name", "")
                for item in memory.suppliers
            )
            if name
        }

        for sale in memory.sales:

            if sale.client:
                known_clients.add(sale.client)

            if sale.supplier:
                known_suppliers.add(
                    sale.supplier
                )

        for item in memory.products:

            supplier = item.get("supplier") or ""

            if supplier:
                known_suppliers.add(supplier)

        memory.clients = [
            {"name": name}
            for name in sorted(known_clients)
        ]

        memory.suppliers = [
            {"name": name}
            for name in sorted(known_suppliers)
        ]

        memory.recompute_totals()

    #
    # --------------------------------------------------
    # Lecture des documents

    def _read_documents(
        self,
        memory: BusinessMemory,
        documents,
    ) -> None:

        known = [
            item.get("name", "")
            for item in memory.suppliers
        ]

        result = self.reader.build_into(
            memory,
            documents,
            known_suppliers=[
                name
                for name in known
                if name
            ],
        )

        self.excel_errors = list(
            self.reader.reader.errors
        )

        self.documents_read = list(
            self.reader.reader.report
        )

        self.reference_sheet = (
            self.reader.reader.reference_sheet
        )

        self.sheets_skipped = list(
            self.reader.reader.sheet_decisions
        )

        self.merged = list(
            self.reader.reader.merges
        )

        for origin in self.reader.reader.origins:

            if origin["supplier"]:

                self.excel_errors.append(
                    "Origine : "
                    f"{origin['document']} "
                    f"-> {origin['supplier']} "
                    f"({origin['source']})"
                )

        self.pending_merges = (
            self.reader.reader.pending
        )

        print(
            "[LECTURE]",
            f"ventes={result['sales']}",
            "|",
            f"produits={result['products']}",
            "|",
            f"ignore={result['ignored']}",
            "|",
            f"documents={len(self.documents_read)}",
            "|",
            f"fusions={len(self.merged)}",
            "|",
            f"cache={result['cached']}",
            "|",
            f"relus={result['reread']}",
        )

    #
    # --------------------------------------------------
    # Construction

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

        self._load_referential(documents)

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

        self._read_documents(
            memory,
            documents,
        )

        self._rebuild_referentials(
            memory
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
