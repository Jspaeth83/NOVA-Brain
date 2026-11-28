class ProductOpportunityBuilder:

    def build(
        self,
        products,
    ):

        opportunities = []

        for product in products:

            name = product.get(
                "name",
                "",
            )

            if not name:
                continue

            price = float(
                product.get(
                    "price",
                    0,
                )
            )

            opportunities.append(
                {
                    "client": None,
                    "supplier": product.get(
                        "supplier",
                        "",
                    ),
                    "product": name,
                    "price": price,
                    "revenue": 0.0,
                    "commission": 0.0,
                }
            )

        return opportunities