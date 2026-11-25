from backend.core.memory.product_price import (
    ProductPrice,
)


class ProductPriceRegistry:

    def __init__(self):

        self.prices: list[
            ProductPrice
        ] = []

    def add(
        self,
        price: ProductPrice,
    ):

        self.prices.append(
            price
        )

    def count(
        self,
    ):

        return len(
            self.prices
        )

    def all(
        self,
    ):

        return self.prices