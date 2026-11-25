from backend.core.memory.product_entity_extractor import (
    ProductEntityExtractor,
)

from backend.core.memory.product_registry import (
    ProductRegistry,
)


class ProductEntityPipeline:

    def __init__(self):

        self.extractor = (
            ProductEntityExtractor()
        )

        self.registry = (
            ProductRegistry()
        )

    def process(
        self,
        documents,
    ):

        self.registry = (
            ProductRegistry()
        )

        for document in documents:

            if not document.extraction_success:
                continue

            products = (
                self.extractor.extract(
                    document.content,
                    document.record.document,
                )
            )

            for product in products:

                self.registry.add(
                    product
                )

        return self.registry