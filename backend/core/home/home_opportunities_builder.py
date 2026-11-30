class HomeOpportunitiesBuilder:

    def build(
        self,
        analysis,
    ):

        opportunities = []

        for client in (
            analysis.get(
                "clients_potentiel",
                [],
            )[:5]
        ):

            opportunities.append(
                {
                    "type": "client",
                    "title": (
                        client.get(
                            "client",
                            "",
                        )
                    ),
                    "score": (
                        client.get(
                            "score",
                            0,
                        )
                    ),
                    "revenue": (
                        client.get(
                            "revenue",
                            0,
                        )
                    ),
                }
            )

        for recommendation in (
            analysis.get(
                "recommendations",
                [],
            )[:5]
        ):

            opportunities.append(
                {
                    "type": (
                        "recommendation"
                    ),
                    "title": (
                        recommendation.get(
                            "title",
                            "",
                        )
                    ),
                    "score": 80,
                    "revenue": 0,
                }
            )

        for opportunity in (
            analysis.get(
                "opportunities",
                [],
            )[:5]
        ):

            opportunities.append(
                {
                    "type": (
                        "nova"
                    ),
                    "title": (
                        opportunity.get(
                            "title",
                            "",
                        )
                    ),
                    "score": (
                        opportunity.get(
                            "score",
                            70,
                        )
                    ),
                    "revenue": (
                        opportunity.get(
                            "value",
                            0,
                        )
                    ),
                }
            )

        opportunities.sort(
            key=lambda x: (
                x["score"]
            ),
            reverse=True,
        )

        return opportunities[:10]