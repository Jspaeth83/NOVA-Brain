from backend.storage.vault.product_registry import (
    ProductRegistry,
)


class SupplierSummary:

    def __init__(self):

        self.registry = (
            ProductRegistry()
        )

    def build(
        self,
        supplier_name: str,
    ):

        products = (
            self.registry.get_products(
                supplier_name
            )
        )

        return {
            "supplier": supplier_name,
            "products_count": len(
                products
            ),
            "products": products,
        }