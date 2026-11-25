from backend.core.memory.document_type_classifier import (
    DocumentTypeClassifier,
)

from backend.core.memory.document_classification_result import (
    DocumentClassificationResult,
)


class DocumentClassifierEngine:

    def __init__(self):

        self.classifier = (
            DocumentTypeClassifier()
        )

    def classify_document(
        self,
        document,
    ) -> DocumentClassificationResult:

        document_type = (
            self.classifier.classify(
                document.content
            )
        )

        return (
            DocumentClassificationResult(
                document_type=document_type,
                confidence=1.0,
                source_document=document.record.document,
                extracted_text_length=len(
                    document.content
                ),
            )
        )