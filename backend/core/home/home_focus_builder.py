class HomeFocusBuilder:

    def build(
        self,
        sales=None,
    ):

        sales = sales or {}

        focus = []

        for item in sales.get(
            "opportunities",
            [],
        )[:3]:

            focus.append(
                {
                    "title": item.get(
                        "title",
                        "",
                    ),
                    "reason": item.get(
                        "detail",
                        "",
                    ),
                    "impact": item.get(
                        "impact",
                        0,
                    ),
                }
            )

        return focus
