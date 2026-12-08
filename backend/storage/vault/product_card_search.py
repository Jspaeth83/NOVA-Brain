from backend.storage.vault.product_card_registry import (
    ProductCardRegistry,
)


class ProductCardSearch:

    def __init__(self):

        self.registry = (
            ProductCardRegistry()
        )

    def find(
        self,
        product_name: str,
    ):

        return self.registry.get_card(
            product_name
        )