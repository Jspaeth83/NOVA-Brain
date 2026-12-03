class HomeOpportunitiesBuilder:

    def build(
        self,
        sales=None,
    ):

        sales = sales or {}

        opportunities = []

        for item in sales.get(
            "opportunities",
            [],
        )[:10]:

            opportunities.append(
                {
                    "type": item.get(
                        "type",
                        "",
                    ),
                    "title": item.get(
                        "title",
                        "",
                    ),
                    "detail": item.get(
                        "detail",
                        "",
                    ),
                    "impact": item.get(
                        "impact",
                        0,
                    ),
                    "revenue": item.get(
                        "revenue",
                        0,
                    ),
                }
            )

        return opportunities
