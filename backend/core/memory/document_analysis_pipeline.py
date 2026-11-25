from backend.core.memory.document_entity_extractor import (
    DocumentEntityExtractor,
)

from backend.core.memory.document_entity_registry import (
    DocumentEntityRegistry,
)


class DocumentAnalysisPipeline:

    def __init__(self):

        self.extractor = (
            DocumentEntityExtractor()
        )

        self.registry = (
            DocumentEntityRegistry()
        )

    def analyze(
        self,
        documents,
    ):

        for document in documents:

            if not document.extraction_success:
                continue

            entities = (
                self.extractor.extract(
                    document
                )
            )

            self.registry.add_entities(
                entities
            )

        return self.registry