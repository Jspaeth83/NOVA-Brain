from backend.core.memory.business_entity import (
    BusinessEntity,
)

from backend.core.memory.business_entity_type import (
    BusinessEntityType,
)

from backend.core.memory.document_type_classifier import (
    DocumentTypeClassifier,
)


class BusinessEntityExtractor:

    def __init__(self):

        self.classifier = (
            DocumentTypeClassifier()
        )

    def extract(
        self,
        document,
    ):

        entities = []

        document_type = (
            self.classifier.classify(
                document.content
            )
        )

        entity_type_mapping = {
            "PRICE_LIST": BusinessEntityType.PRICE_LIST,
            "ORDER": BusinessEntityType.ORDER,
            "CONTRACT": BusinessEntityType.CONTRACT,
            "OFFER": BusinessEntityType.OFFER,
            "PROMOTION": BusinessEntityType.OFFER,
        }

        entity_type = (
            entity_type_mapping.get(
                document_type,
                BusinessEntityType.UNKNOWN,
            )
        )

        entity = BusinessEntity(
            entity_type=entity_type.value,
            name=document.record.document,
            confidence=1.0,
            source_documents=[
                document.record.document
            ],
        )

        entities.append(
            entity
        )

        return entities