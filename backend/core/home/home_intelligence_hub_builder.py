from backend.core.home.home_daily_actions_builder import (
    HomeDailyActionsBuilder,
)

from backend.core.home.home_market_briefing_builder import (
    HomeMarketBriefingBuilder,
)

from backend.core.home.home_weather_briefing_builder import (
    HomeWeatherBriefingBuilder,
)

from backend.core.home.home_competitive_briefing_builder import (
    HomeCompetitiveBriefingBuilder,
)

from backend.core.home.home_morning_briefing_builder import (
    HomeMorningBriefingBuilder,
)


class HomeIntelligenceHubBuilder:

    def __init__(self):

        self.daily_actions = (
            HomeDailyActionsBuilder()
        )

        self.market = (
            HomeMarketBriefingBuilder()
        )

        self.weather = (
            HomeWeatherBriefingBuilder()
        )

        self.competitive = (
            HomeCompetitiveBriefingBuilder()
        )

        self.morning = (
            HomeMorningBriefingBuilder()
        )

    def build(
        self,
        home,
        analysis,
    ):

        return {

            "morning_briefing": (
                self.morning.build(
                    home
                )
            ),

            "daily_actions": (
                self.daily_actions.build(
                    analysis
                )
            ),

            "market": (
                self.market.build(
                    analysis
                )
            ),

            "weather": (
                self.weather.build(
                    analysis
                )
            ),

            "competitive": (
                self.competitive.build(
                    analysis
                )
            ),

        }