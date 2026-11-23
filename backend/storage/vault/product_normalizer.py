class ProductNormalizer:

    def normalize(
        self,
        products: list,
    ):

        clean_products = []
        appellations = []

        for product in products:

            if (
                "AOC"
                in product.upper()
            ):

                appellations.append(
                    product
                )

            else:

                clean_products.append(
                    product
                )

        return {
            "products":
            sorted(
                clean_products
            ),
            "appellations":
            sorted(
                appellations
            ),
        }