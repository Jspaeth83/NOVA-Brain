from backend.core.memory.business_memory import (
    BusinessMemory,
)

from backend.core.memory.document_analysis_pipeline import (
    DocumentAnalysisPipeline,
)

from backend.core.memory.universal_memory_populator import (
    UniversalMemoryPopulator,
)

from backend.storage.documents.document_intelligence_engine import (
    DocumentIntelligenceEngine,
)


class DocumentMemoryBuilderV2:

    def __init__(
        self,
        vault_path: str,
    ):
        self.vault_path = vault_path

        self.engine = (
            DocumentIntelligenceEngine()
        )

        self.pipeline = (
            DocumentAnalysisPipeline()
        )

        self.populator = (
            UniversalMemoryPopulator()
        )

    def build(self) -> BusinessMemory:

        memory = BusinessMemory()

        documents = self.engine.analyze_directory(
            self.vault_path
        )

        registry = self.pipeline.analyze(
            documents
        )

        memory = self.populator.populate(
            memory,
            registry,
        )

        return memory