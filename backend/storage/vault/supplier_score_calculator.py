class SupplierScoreCalculator:

    def calculate(
        self,
        supplier_card: dict,
    ):

        score = 0

        score += (
            len(
                supplier_card.get(
                    "products",
                    [],
                )
            )
            * 10
        )

        score += (
            len(
                supplier_card.get(
                    "emails",
                    [],
                )
            )
            * 5
        )

        score += (
            len(
                supplier_card.get(
                    "years",
                    [],
                )
            )
            * 2
        )

        score += (
            supplier_card.get(
                "documents",
                0,
            )
            * 3
        )

        return {
            "supplier":
            supplier_card[
                "supplier_name"
            ],
            "score": score,
        }