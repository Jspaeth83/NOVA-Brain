class HomeFocusBuilder:

    def build(
        self,
        analysis,
    ):

        recommendations = (
            analysis.get(
                "recommendations",
                []
            )
        )

        focus = []

        for recommendation in (
            recommendations[:3]
        ):

            focus.append(
                {
                    "title": recommendation.get(
                        "title",
                        "",
                    ),
                    "reason": recommendation.get(
                        "reason",
                        "",
                    ),
                    "impact": recommendation.get(
                        "impact",
                        0,
                    ),
                }
            )

        return focus