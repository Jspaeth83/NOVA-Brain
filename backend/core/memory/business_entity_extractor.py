from pathlib import Path

from backend.core.memory.business_entity import (
    BusinessEntity,
)

from backend.core.memory.business_entity_detector import (
    BusinessEntityDetector,
)

from backend.core.memory.business_entity_type import (
    BusinessEntityType,
)
from backend.core.memory.document_kind_classifier import (
    DocumentKindClassifier,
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

        classification = DocumentKindClassifier().classify(
            Path(document.record.path),
            document.content or "",
        )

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

        source_document = (
            document.record.document
            or ""
        )

        supplier = (
            document.record.supplier
        )

        metadata = {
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
        }

        #
        # Fournisseur
        #

        if (
            supplier
            and supplier.strip()
        ):

            entities.append(
                BusinessEntity(
                    entity_type=(
                        BusinessEntityType.SUPPLIER.value
                    ),
                    name=supplier.strip(),
                    confidence=1.0,
                    source_documents=[
                        source_document
                    ],
                    metadata=metadata,
                )
            )

        #
        # Commandes
        #

        if (
            entity_type
            == BusinessEntityType.ORDER
            and classification["kind"]
            == DocumentKindClassifier.COMMANDE
        ):

            entities.append(
                BusinessEntity(
                    entity_type=(
                        BusinessEntityType.ORDER.value
                    ),
                    name=source_document,
                    confidence=1.0,
                    source_documents=[
                        source_document
                    ],
                    metadata=metadata,
                )
            )

        #
        # Contrats
        #

        if (
            entity_type
            == BusinessEntityType.CONTRACT
        ):

            entities.append(
                BusinessEntity(
                    entity_type=(
                        BusinessEntityType.CONTRACT.value
                    ),
                    name=source_document,
                    confidence=1.0,
                    source_documents=[
                        source_document
                    ],
                    metadata=metadata,
                )
            )

        #
        # Produits uniquement
        #

        if (
            entity_type
            == BusinessEntityType.PRODUCT
            and classification["kind"]
            == DocumentKindClassifier.TARIF
        ):

            entities.append(
                BusinessEntity(
                    entity_type=(
                        BusinessEntityType.PRODUCT.value
                    ),
                    name=source_document,
                    confidence=1.0,
                    source_documents=[
                        source_document
                    ],
                    metadata=metadata,
                )
            )

        return entities