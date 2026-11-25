from backend.core.memory.product_entity import (
    ProductEntity,
)


class ProductRegistry:

    def __init__(self):

        self.products: list[
            ProductEntity
        ] = []

    def add(
        self,
        product: ProductEntity,
    ):

        self.products.append(
            product
        )

    def count(
        self,
    ):

        return len(
            self.products
        )

    def all(
        self,
    ):

        return self.products