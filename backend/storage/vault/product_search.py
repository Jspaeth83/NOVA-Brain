from backend.storage.vault.product_registry import (
    ProductRegistry,
)


class ProductSearch:

    def __init__(self):

        self.registry = (
            ProductRegistry()
        )

    def search(
        self,
        keyword: str,
    ):

        keyword = keyword.lower()

        results = []

        data = (
            self.registry._load()
        )

        for (
            supplier,
            products,
        ) in data.items():

            for product in products:

                if (
                    keyword
                    in product.lower()
                ):

                    results.append(
                        {
                            "supplier": supplier,
                            "product": product,
                        }
                    )

        return results