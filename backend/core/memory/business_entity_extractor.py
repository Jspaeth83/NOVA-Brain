from backend.core.memory.business_entity import (
    BusinessEntity,
)

from backend.core.memory.business_entity_detector import (
    BusinessEntityDetector,
)

from backend.core.memory.product_ean_extractor import (
    ProductEanExtractor,
)

from backend.core.memory.product_packaging_extractor import (
    ProductPackagingExtractor,
)


class BusinessEntityExtractor:

    def __init__(self):

        self.detector = (
            BusinessEntityDetector()
        )

        self.ean_extractor = (
            ProductEanExtractor()
        )

        self.packaging_extractor = (
            ProductPackagingExtractor()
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

        eans = (
            self.ean_extractor.extract(
                document.content
            )
        )

        packagings = (
            self.packaging_extractor.extract(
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
                "source_path": (
                    document.record.path
                ),
                "ean_count": len(
                    eans
                ),
                "packaging_count": len(
                    packagings
                ),
            },
        )

        entities.append(
            entity
        )

        return entities