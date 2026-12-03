class HomeMessageBuilder:

    def build(
        self,
        home_dashboard,
    ):

        home = home_dashboard["home"]

        summary = home["summary"]

        priority = home["priority"]

        message = summary.get(
            "message",
            "",
        )

        title = priority.get(
            "title",
            "",
        )

        if title:

            message = (
                f"{message} Priorite "
                f"actuelle : {title}."
            )

        sales = home.get("sales", {})

        return {
            "title": (
                "Voici ce qui merite "
                "votre attention."
            ),
            "message": message,
            "revenue": sales.get(
                "total_revenue",
                0,
            ),
            "commission": sales.get(
                "total_commission",
                0,
            ),
        }
