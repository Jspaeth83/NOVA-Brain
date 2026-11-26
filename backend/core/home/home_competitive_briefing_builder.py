class HomeCompetitiveBriefingBuilder:

    def build(
        self,
        analysis,
    ):

        signals = (
            analysis.get(
                "competitive_signals",
                []
            )
        )

        return {

            "count": len(
                signals
            ),

            "signals": (
                signals[:3]
            ),

        }