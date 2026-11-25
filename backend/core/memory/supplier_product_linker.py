from backend.core.memory.supplier_name_extractor import (
    SupplierNameExtractor,
)


class SupplierProductLinker:

    def __init__(self):

        self.supplier_extractor = (
            SupplierNameExtractor()
        )

    def enrich(
        self,
        products,
        text: str,
    ):

        suppliers = (
            self.supplier_extractor.extract(
                text
            )
        )

        supplier_name = ""

        if suppliers:
            supplier_name = suppliers[0]

        for product in products:

            product.supplier = (
                supplier_name
            )

            if supplier_name:
                product.confidence = 1.0

        return products