from backend.storage.vault.product_registry import (
    ProductRegistry,
)


class SupplierSearch:

    def __init__(self):

        self.registry = (
            ProductRegistry()
        )

    def find_products(
        self,
        supplier_name: str,
    ):

        return (
            self.registry.get_products(
                supplier_name
            )
        )