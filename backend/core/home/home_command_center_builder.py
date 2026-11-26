from backend.core.home.home_scoreboard_builder import (
    HomeScoreboardBuilder,
)

from backend.core.home.home_growth_tracker_builder import (
    HomeGrowthTrackerBuilder,
)

from backend.core.home.home_revenue_opportunity_builder import (
    HomeRevenueOpportunityBuilder,
)

from backend.core.home.home_context_builder import (
    HomeContextBuilder,
)

from backend.core.home.home_startup_state_builder import (
    HomeStartupStateBuilder,
)

from backend.core.home.home_intelligence_hub_builder import (
    HomeIntelligenceHubBuilder,
)


class HomeCommandCenterBuilder:

    def __init__(self):

        self.scoreboard = (
            HomeScoreboardBuilder()
        )

        self.growth = (
            HomeGrowthTrackerBuilder()
        )

        self.revenue = (
            HomeRevenueOpportunityBuilder()
        )

        self.context = (
            HomeContextBuilder()
        )

        self.startup = (
            HomeStartupStateBuilder()
        )

        self.intelligence = (
            HomeIntelligenceHubBuilder()
        )

    def build(
        self,
        memory,
        analysis,
        home,
    ):

        return {

            "startup": (
                self.startup.build(
                    memory,
                )
            ),

            "context": (
                self.context.build(
                    memory,
                    analysis,
                )
            ),

            "scoreboard": (
                self.scoreboard.build(
                    memory,
                    analysis,
                )
            ),

            "growth": (
                self.growth.build(
                    memory,
                )
            ),

            "revenue_opportunity": (
                self.revenue.build(
                    analysis,
                )
            ),

            "intelligence": (
                self.intelligence.build(
                    home,
                    analysis,
                )
            ),

        }