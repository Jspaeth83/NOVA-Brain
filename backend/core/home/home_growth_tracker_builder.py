class HomeGrowthTrackerBuilder:

    def build(
        self,
        memory,
    ):

        revenue = getattr(
            memory,
            "total_revenue",
            0,
        )

        commission = getattr(
            memory,
            "total_commission",
            0,
        )

        return {

            "current_revenue": revenue,

            "current_commission": (
                commission
            ),

            "growth_target": 0,

            "forecast_revenue": revenue,

            "forecast_commission": (
                commission
            ),

            "progress": 0,

        }