from backend.core.memory.document_classifier_engine import (
    DocumentClassifierEngine,
)

from backend.core.memory.document_classification_registry import (
    DocumentClassificationRegistry,
)


class DocumentClassificationPipeline:

    def __init__(self):

        self.engine = (
            DocumentClassifierEngine()
        )

        self.registry = (
            DocumentClassificationRegistry()
        )

    def classify(
        self,
        documents,
    ):

        for document in documents:

            if not document.extraction_success:
                continue

            result = (
                self.engine.classify_document(
                    document
                )
            )

            self.registry.add(
                result
            )

        return self.registry