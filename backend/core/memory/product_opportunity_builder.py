class ProductOpportunityBuilder:

    def build(
        self,
        products,
    ):

        opportunities = []

        for product in products:

            if not product.get(
                "name"
            ):
                continue

            opportunities.append(
                {
                    "client": "PROSPECT",
                    "supplier": product.get(
                        "supplier",
                        "",
                    ),
                    "product": product.get(
                        "name",
                        "",
                    ),
                    "revenue": (
                        product.get(
                            "price",
                            0,
                        )
                        * 100
                    ),
                    "commission": (
                        product.get(
                            "price",
                            0,
                        )
                        * 15
                    ),
                }
            )

        return opportunities