class HomeDailyActionsBuilder:

    def build(
        self,
        analysis,
    ):

        actions = []

        for action in analysis.get(
            "actions_semaine",
            [],
        )[:5]:

            actions.append(
                {
                    "client": action.get(
                        "client",
                        "",
                    ),
                    "title": action.get(
                        "title",
                        "",
                    ),
                    "impact": action.get(
                        "impact",
                        0,
                    ),
                }
            )

        return actions