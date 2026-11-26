class HomeForecastBuilder:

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

            "revenue": revenue,

            "commission": commission,

            "message": (
                f"CA analysé : "
                f"{round(revenue, 2)} €, "
                f"commission analysée : "
                f"{round(commission, 2)} €."
            ),

        }