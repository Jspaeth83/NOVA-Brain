from backend.core.memory.business_entity import (
    BusinessEntity,
)

from backend.core.memory.business_entity_detector import (
    BusinessEntityDetector,
)


class BusinessEntityExtractor:

    def __init__(self):

        self.detector = (
            BusinessEntityDetector()
        )

    def extract(
        self,
        document,
    ):

        entities = []

        entity_type = (
            self.detector.detect(
                document.content
            )
        )

        entity = BusinessEntity(
            entity_type=entity_type.value,
            name=document.record.document,
            confidence=1.0,
            source_documents=[
                document.record.document
            ],
            metadata={
                "document_type": (
                    entity_type.value
                ),
                "extension": (
                    document.record.extension
                ),
            },
        )

        entities.append(
            entity
        )

        return entities