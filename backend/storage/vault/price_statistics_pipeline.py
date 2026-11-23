class PriceStatisticsPipeline:

    def build(
        self,
        prices: list,
    ):

        values = []

        for price in prices:

            values.append(
                float(
                    price.replace(
                        ",",
                        ".",
                    )
                )
            )

        if not values:

            return {
                "count": 0,
                "min": 0,
                "max": 0,
                "average": 0,
            }

        return {
            "count":
            len(values),
            "min":
            min(values),
            "max":
            max(values),
            "average":
            round(
                sum(values)
                / len(values),
                2,
            ),
        }