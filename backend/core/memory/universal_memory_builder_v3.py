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

from backend.core.memory.entity_registry import (
    EntityRegistry,
)

from backend.core.memory.referential_reader import (
    ReferentialReader,
)

from backend.core.memory.portfolio import (
    Portfolio,
)

from backend.core.memory.universal_document_reader import (
    UniversalDocumentReader,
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

        self.reader = UniversalDocumentReader(
            registry=self.registry
        )

        self.excel_errors = []

        self.referential_errors = []

        self.aliases_declared = 0

        self.merged = []

        self.pending_merges = []

        self.documents_read = []
        self.classified_documents = []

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

        self.reader.reset()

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
            self.reader.errors
        )

        self.documents_read = list(
            self.reader.report
        )
        self.classified_documents = list(
            self.reader.classified_documents
        )

        self.reference_sheet = (
            self.reader.reference_sheet
        )

        self.sheets_skipped = list(
            self.reader.sheet_decisions
        )

        self.merged = list(
            self.reader.merges
        )

        for origin in self.reader.origins:

            if origin["supplier"]:

                self.excel_errors.append(
                    "Origine : "
                    f"{origin['document']} "
                    f"-> {origin['supplier']} "
                    f"({origin['source']})"
                )

        self.pending_merges = (
            self.reader.pending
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

        roots = [Path(self.vault_path)]
        preclassified = {}
        for document in documents:
            path = Path(document.record.path)
            preclassified[str(path.resolve())] = (
                self.reader.kinds.classify(
                    path,
                    document.content or "",
                    roots=roots,
                )
            )

        source_documents = [
            document
            for document in documents
            if not preclassified[
                str(Path(document.record.path).resolve())
            ]["tracked"]
        ]

        self._load_referential(source_documents)

        entity_registry = (
            self.entity_pipeline.process(
                source_documents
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

        classifications = {
            entry["path"]: entry
            for entry in self.classified_documents
        }

        def classification_for(document):
            try:
                path = str(
                    Path(document.record.path).resolve()
                )
            except OSError:
                return {}
            return classifications.get(path, {})

        sales_documents = [
            document
            for document in documents
            if classification_for(document).get("commercial")
        ]
        tariff_documents = [
            document
            for document in documents
            if classification_for(document).get("kind")
            == "tarif"
        ]

        product_registry = self.product_pipeline.process(
            tariff_documents
        )

        self._rebuild_referentials(
            memory
        )

        memory = (
            self.business_fact_engine.process(
                sales_documents,
                memory,
            )
        )

        fact_registry = (
            self.business_fact_pipeline.process(
                sales_documents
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
