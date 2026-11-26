from backend.core.home.home_engine import (
    HomeEngine,
)

from backend.core.home.home_forecast_builder import (
    HomeForecastBuilder,
)

from backend.core.home.home_greeting_builder import (
    HomeGreetingBuilder,
)

from backend.core.home.home_insight_builder import (
    HomeInsightBuilder,
)

from backend.core.home.home_message_builder import (
    HomeMessageBuilder,
)


class HomeDashboardBuilder:

    def __init__(self):

        self.greeting = (
            HomeGreetingBuilder()
        )

        self.home = (
            HomeEngine()
        )

        self.forecast = (
            HomeForecastBuilder()
        )

        self.insight = (
            HomeInsightBuilder()
        )

        self.message = (
            HomeMessageBuilder()
        )

    def build(
        self,
        memory,
        analysis,
    ):

        home = (
            self.home.build(
                memory,
                analysis,
            )
        )

        dashboard = {

            "greeting": (
                self.greeting.build()
            ),

            "home": home,

            "forecast": (
                self.forecast.build(
                    memory,
                )
            ),

            "insight": (
                self.insight.build(
                    memory,
                    analysis,
                )
            ),

        }

        dashboard[
            "message"
        ] = self.message.build(
            dashboard
        )

        return dashboard