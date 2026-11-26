class HomeRevenueOpportunityBuilder:

    def build(
        self,
        analysis,
    ):

        total_impact = 0

        for recommendation in (
            analysis.get(
                "recommendations",
                [],
            )
        ):

            total_impact += (
                recommendation.get(
                    "impact",
                    0,
                )
            )

        return {

            "estimated_impact": (
                total_impact
            ),

            "recommendations": len(
                analysis.get(
                    "recommendations",
                    [],
                )
            ),

            "message": (
                f"NOVA a identifié "
                f"{total_impact:,.0f} € "
                f"de potentiel."
            ),

        }