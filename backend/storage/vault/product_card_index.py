from backend.storage.vault.product_card_registry import (
    ProductCardRegistry,
)


class ProductCardIndex:

    def __init__(self):

        self.registry = (
            ProductCardRegistry()
        )

    def get_product_names(self):

        cards = (
            self.registry._load()
        )

        return sorted(
            cards.keys()
        )

    def count_products(self):

        return len(
            self.get_product_names()
        )