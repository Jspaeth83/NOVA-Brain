class HomeWeatherBriefingBuilder:

    def build(
        self,
        analysis,
    ):

        signals = (
            analysis.get(
                "weather_signals",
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