class HomeMarketBriefingBuilder:

    def build(
        self,
        analysis,
    ):

        signals = (
            analysis.get(
                "market_signals",
                []
            )
        )

        opportunities = (
            analysis.get(
                "market_opportunities",
                []
            )
        )

        return {

            "signals_count": len(
                signals
            ),

            "opportunities_count": len(
                opportunities
            ),

            "signals": signals[:3],

            "opportunities": (
                opportunities[:3]
            ),

        }