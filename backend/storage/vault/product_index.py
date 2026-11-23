from backend.storage.vault.product_registry import (
    ProductRegistry,
)


class ProductIndex:

    def __init__(self):

        self.registry = (
            ProductRegistry()
        )

    def build_index(self):

        data = (
            self.registry._load()
        )

        index = {}

        for (
            supplier,
            products,
        ) in data.items():

            for product in products:

                if (
                    product
                    not in index
                ):

                    index[
                        product
                    ] = []

                index[
                    product
                ].append(
                    supplier
                )

        return index