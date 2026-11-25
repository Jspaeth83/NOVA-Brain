from backend.core.memory.business_entity_extractor import (
    BusinessEntityExtractor,
)

from backend.core.memory.business_entity_registry import (
    BusinessEntityRegistry,
)


class BusinessEntityPipeline:

    def __init__(self):

        self.extractor = (
            BusinessEntityExtractor()
        )

        self.registry = (
            BusinessEntityRegistry()
        )

    def process(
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

            for entity in entities:

                self.registry.add(
                    entity
                )

        return self.registry