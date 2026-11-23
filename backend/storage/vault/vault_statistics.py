from backend.storage.vault.product_registry import (
    ProductRegistry,
)
from backend.storage.vault.supplier_index import (
    SupplierIndex,
)


class VaultStatistics:

    def __init__(self):

        self.product_registry = (
            ProductRegistry()
        )

        self.supplier_index = (
            SupplierIndex()
        )

    def build(self):

        suppliers = (
            self.supplier_index
            .get_supplier_names()
        )

        total_products = 0

        for supplier in suppliers:

            products = (
                self.product_registry
                .get_products(
                    supplier
                )
            )

            total_products += len(
                products
            )

        return {
            "suppliers_count":
            len(suppliers),
            "products_count":
            total_products,
        }