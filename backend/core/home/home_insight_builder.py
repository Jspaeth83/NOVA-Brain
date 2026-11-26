class HomeInsightBuilder:

    def build(
        self,
        memory,
        analysis,
    ):

        opportunities = len(
            memory.opportunities
        )

        recommendations = len(
            analysis.get(
                "recommendations",
                [],
            )
        )

        risks = len(
            analysis.get(
                "clients_risque",
                [],
            )
        )

        return {

            "headline": (
                "Voici ce qui mérite "
                "votre attention."
            ),

            "opportunities": (
                opportunities
            ),

            "recommendations": (
                recommendations
            ),

            "risks": (
                risks
            ),

        }