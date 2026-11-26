from backend.core.home.home_dashboard_builder import (
    HomeDashboardBuilder,
)

from backend.core.home.home_insight_builder import (
    HomeInsightBuilder,
)

from backend.core.home.home_message_builder import (
    HomeMessageBuilder,
)


class HomePayloadBuilder:

    def __init__(self):

        self.dashboard = (
            HomeDashboardBuilder()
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

        dashboard = (
            self.dashboard.build(
                memory,
                analysis,
            )
        )

        return {

            **dashboard,

            "insight": (
                self.insight.build(
                    memory,
                    analysis,
                )
            ),

            "message": (
                self.message.build(
                    dashboard,
                )
            ),

        }