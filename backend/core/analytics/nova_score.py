class NovaScore:

    def calculate(
        self,
        customer,
        days_since_order,
    ):

        score = 0

        # POIDS CA
        share = customer["share"]

        score += min(
            share * 3,
            30,
        )

        # TICKET MOYEN
        average_order = customer[
            "average_order"
        ]

        score += min(
            average_order / 100,
            20,
        )

        # FREQUENCE
        orders = customer[
            "orders"
        ]

        score += min(
            orders,
            20,
        )

        # RECENCE

        if days_since_order <= 30:

            score += 20

        elif days_since_order <= 60:

            score += 10

        elif days_since_order <= 90:

            score += 5

        # SEGMENT

        segment = customer[
            "segment"
        ]

        if (
            segment
            == "Stratégique"
        ):

            score += 10

        elif (
            segment
            == "Potentiel"
        ):

            score += 5

        return round(
            min(score, 100),
            1,
        )