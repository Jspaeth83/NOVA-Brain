from backend.core.memory.product_ean_extractor import (
    ProductEanExtractor,
)

from .product_packaging_extractor import (
    ProductPackagingExtractor,
)

from backend.core.memory.product_price_extractor import (
    ProductPriceExtractor,
)

from backend.core.memory.product_entity import (
    ProductEntity,
)


class ProductEntityExtractor:

    def __init__(self):

        self.ean_extractor = (
            ProductEanExtractor()
        )

        self.packaging_extractor = (
            ProductPackagingExtractor()
        )

        self.price_extractor = (
            ProductPriceExtractor()
        )

    def extract(
        self,
        text: str,
        source_document: str = "",
    ):

        products = []

        eans = (
            self.ean_extractor.extract(
                text
            )
        )

        packagings = (
            self.packaging_extractor.extract(
                text
            )
        )

        prices = (
            self.price_extractor.extract(
                text,
                source_document,
            )
        )

        max_items = max(
            len(eans),
            len(packagings),
            len(prices),
            1,
        )

        for index in range(
            max_items
        ):

            product = ProductEntity()

            product.source_document = (
                source_document
            )

            product.confidence = 0.5

            if index < len(eans):
                product.ean = (
                    eans[index]
                )

            if index < len(packagings):
                product.packaging = (
                    packagings[index]
                )

            if index < len(prices):
                product.price = (
                    prices[index].price
                )

            products.append(
                product
            )

        return products