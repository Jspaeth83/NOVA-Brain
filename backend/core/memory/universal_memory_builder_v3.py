from backend.core.memory.business_entity_pipeline import (
    BusinessEntityPipeline,
)

from backend.core.memory.business_memory import (
    BusinessMemory,
)

from backend.core.memory.business_memory_populator import (
    BusinessMemoryPopulator,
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

        self.memory_populator = (
            BusinessMemoryPopulator()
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

        memory = BusinessMemory()

        memory = (
            self.memory_populator.populate(
                memory,
                entity_registry,
            )
        )

        return memory