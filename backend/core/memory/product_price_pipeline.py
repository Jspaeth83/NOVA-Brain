from backend.core.memory.product_price_extractor import (
    ProductPriceExtractor,
)

from backend.core.memory.product_price_registry import (
    ProductPriceRegistry,
)


class ProductPricePipeline:

    def __init__(self):

        self.extractor = (
            ProductPriceExtractor()
        )

        self.registry = (
            ProductPriceRegistry()
        )

    def process(
        self,
        documents,
    ):

        for document in documents:

            if not document.extraction_success:
                continue

            prices = (
                self.extractor.extract(
                    document.content,
                    document.record.document,
                )
            )

            for price in prices:

                self.registry.add(
                    price
                )

        return self.registry