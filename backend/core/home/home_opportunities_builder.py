class HomeOpportunitiesBuilder:

    def build(
        self,
        analysis,
    ):

        opportunities = []

        for client in analysis.get(
            "clients_potentiel",
            [],
        )[:5]:

            opportunities.append(
                {
                    "client": client.get(
                        "client",
                        "",
                    ),
                    "score": client.get(
                        "score",
                        0,
                    ),
                    "revenue": client.get(
                        "revenue",
                        0,
                    ),
                }
            )

        return opportunities