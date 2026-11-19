class ClientSegmentation:

    def classify(self, customers):

        results = []

        for customer in customers:

            revenue = customer["revenue"]
            orders = customer["orders"]
            average_order = customer[
                "average_order"
            ]
            share = customer["share"]

            segment = "Standard"

            if share >= 8:

                segment = (
                    "Stratégique"
                )

            elif (
                average_order >= 1500
                and orders <= 10
            ):

                segment = (
                    "Potentiel"
                )

            results.append(
                {
                    **customer,
                    "segment": segment,
                }
            )

        return results