class HomeForecastBuilder:

    def build(
        self,
        memory,
        sales=None,
    ):

        sales = sales or {}

        revenue = sales.get(
            "total_revenue",
            getattr(
                memory,
                "total_revenue",
                0,
            ),
        )

        commission = sales.get(
            "total_commission",
            getattr(
                memory,
                "total_commission",
                0,
            ),
        )

        by_period = sales.get(
            "revenue_by_period",
            {},
        )

        available = bool(by_period)

        message = (
            "CA reel : "
            f"{round(revenue, 2)} \u20ac, "
            "commissions reelles : "
            f"{round(commission, 2)} \u20ac."
        )

        if available:

            message += (
                f" {len(by_period)} "
                "periode(s) distinguee(s) "
                "dans les documents."
            )

        else:

            message += (
                " Aucune colonne de date "
                "dans les documents : "
                "aucune projection "
                "temporelle ne peut etre "
                "calculee sans inventer de "
                "donnees."
            )

        return {
            "revenue": revenue,
            "commission": commission,
            "by_period": by_period,
            "periods_available": available,
            "message": message,
        }
