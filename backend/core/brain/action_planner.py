class ActionPlanner:

    def build_actions(
        self,
        scored_customers,
    ):

        actions = []

        for customer in scored_customers:

            score = customer.get(
                "score",
                0,
            )

            days_since = customer.get(
                "days_since",
                0,
            )

            action = None

            if (
                days_since > 75
                and score >= 30
            ):

                action = {
                    "priority": "Haute",
                    "client": customer[
                        "client"
                    ],
                    "title": (
                        "Relance client"
                    ),
                    "reason": (
                        f"{days_since} jours "
                        f"sans commande"
                    ),
                    "impact": round(
                        customer[
                            "revenue"
                        ] * 0.15,
                        2,
                    ),
                }

            elif (
                days_since > 45
                and score >= 40
            ):

                action = {
                    "priority": "Moyenne",
                    "client": customer[
                        "client"
                    ],
                    "title": (
                        "Suivi commercial"
                    ),
                    "reason": (
                        f"{days_since} jours "
                        f"sans commande"
                    ),
                    "impact": round(
                        customer[
                            "revenue"
                        ] * 0.10,
                        2,
                    ),
                }

            if action:
                actions.append(
                    action
                )

        actions.sort(
            key=lambda x: x[
                "impact"
            ],
            reverse=True,
        )

        return actions