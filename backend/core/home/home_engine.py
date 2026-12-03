from backend.core.home.home_summary_builder import (
    HomeSummaryBuilder,
)

from backend.core.home.home_priority_builder import (
    HomePriorityBuilder,
)

from backend.core.home.home_alerts_builder import (
    HomeAlertsBuilder,
)

from backend.core.home.home_opportunities_builder import (
    HomeOpportunitiesBuilder,
)

from backend.core.home.home_focus_builder import (
    HomeFocusBuilder,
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

from backend.core.home.home_startup_state_builder import (
    HomeStartupStateBuilder,
)

from backend.core.home.home_sales_payload_builder import (
    HomeSalesPayloadBuilder,
)


class HomeEngine:

    def __init__(self):

        self.summary = (
            HomeSummaryBuilder()
        )

        self.priority = (
            HomePriorityBuilder()
        )

        self.alerts = (
            HomeAlertsBuilder()
        )

        self.opportunities = (
            HomeOpportunitiesBuilder()
        )

        self.focus = (
            HomeFocusBuilder()
        )

        self.forecast = (
            HomeForecastBuilder()
        )

        self.greeting = (
            HomeGreetingBuilder()
        )

        self.insight = (
            HomeInsightBuilder()
        )

        self.message = (
            HomeMessageBuilder()
        )

        self.startup = (
            HomeStartupStateBuilder()
        )

        self.sales_payload = (
            HomeSalesPayloadBuilder()
        )

    def build(
        self,
        memory,
        analysis,
    ):

        sales = (
            self.sales_payload.build(memory)
        )

        result = {
            "startup": (
                self.startup.build(memory)
            ),
            "greeting": (
                self.greeting.build()
            ),
            "summary": (
                self.summary.build(
                    memory,
                    analysis,
                )
            ),
            "priority": (
                self.priority.build(
                    analysis,
                    sales,
                )
            ),
            "alerts": (
                self.alerts.build(
                    analysis,
                    sales,
                )
            ),
            "opportunities": (
                self.opportunities.build(sales)
            ),
            "focus": (
                self.focus.build(sales)
            ),
            "forecast": (
                self.forecast.build(
                    memory,
                    sales,
                )
            ),
            "insight": (
                self.insight.build(
                    memory,
                    sales,
                )
            ),
            "sales": sales,
        }

        result["message"] = (
            self.message.build(
                {"home": result}
            )
        )

        return result
