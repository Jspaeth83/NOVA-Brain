from backend.core.memory.product_ean_extractor import (
    ProductEanExtractor,
)

from backend.core.memory.product_name_extractor import (
    ProductNameExtractor,
)

from backend.core.memory.product_packaging_extractor import (
    ProductPackagingExtractor,
)

from backend.core.memory.product_price_extractor import (
    ProductPriceExtractor,
)

from backend.core.memory.supplier_name_extractor import (
    SupplierNameExtractor,
)

from backend.core.memory.product_entity import (
    ProductEntity,
)


class ProductEntityExtractor:

    def __init__(self):

        self.name_extractor = (
            ProductNameExtractor()
        )

        self.ean_extractor = (
            ProductEanExtractor()
        )

        self.packaging_extractor = (
            ProductPackagingExtractor()
        )

        self.price_extractor = (
            ProductPriceExtractor()
        )

        self.supplier_extractor = (
            SupplierNameExtractor()
        )

    def extract(
        self,
        text: str,
        source_document: str = "",
    ):

        products = []

        product_names = (
            self.name_extractor.extract(
                text
            )
        )

        suppliers = (
            self.supplier_extractor.extract(
                text
            )
        )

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

        supplier_name = ""

        if suppliers:
            supplier_name = suppliers[0]

        max_items = max(
            len(product_names),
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

            product.supplier = (
                supplier_name
            )

            product.confidence = (
                1.0
                if supplier_name
                else 0.5
            )

            if index < len(product_names):
                product.name = (
                    product_names[index]
                )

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