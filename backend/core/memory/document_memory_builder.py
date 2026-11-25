from backend.core.memory.business_memory import BusinessMemory
from backend.storage.documents.document_intelligence_engine import (
    DocumentIntelligenceEngine,
)


class DocumentMemoryBuilder:

    def __init__(self, vault_path: str):
        self.vault_path = vault_path
        self.engine = DocumentIntelligenceEngine()

    def build(self) -> BusinessMemory:

        memory = BusinessMemory()

        documents = self.engine.analyze_directory(
            self.vault_path
        )

        suppliers = set()

        for document in documents:

            if not document.extraction_success:
                continue

            record = document.record

            if (
                record.supplier
                and record.supplier not in suppliers
            ):
                suppliers.add(record.supplier)

                memory.add_supplier(
                    {
                        "name": record.supplier,
                    }
                )

            memory.add_opportunity(
                {
                    "source_document": record.document,
                    "supplier": record.supplier,
                }
            )

        return memory