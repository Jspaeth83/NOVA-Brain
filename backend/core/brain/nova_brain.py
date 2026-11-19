from backend.core.analytics.customer_analytics import (
    CustomerAnalytics,
)

from backend.core.analytics.client_segmentation import (
    ClientSegmentation,
)

from backend.core.analytics.customer_timeline import (
    CustomerTimeline,
)


class NovaBrain:

    def __init__(self):

        self.analytics = (
            CustomerAnalytics()
        )

        self.segmentation = (
            ClientSegmentation()
        )

        self.timeline = (
            CustomerTimeline()
        )

    def analyze(self, memory):

        customers = (
            self.analytics.analyze(
                memory.opportunities
            )
        )

        customers = (
            self.segmentation.classify(
                customers
            )
        )

        timeline = (
            self.timeline.analyze(
                memory.opportunities
            )
        )

        actions = []

        for customer in customers:

            client_name = customer[
                "client"
            ]

            timeline_data = (
                timeline.get(
                    client_name,
                    {},
                )
            )

            days_since = (
                timeline_data.get(
                    "days_since_order",
                    0,
                )
            )

            segment = customer[
                "segment"
            ]

            priority = "Normale"

            action = (
                "Maintenir"
            )

            if (
                segment
                == "Potentiel"
                and days_since > 60
            ):

                priority = (
                    "Haute"
                )

                action = (
                    "Relancer cette semaine"
                )

            elif (
                segment
                == "Stratégique"
                and days_since > 45
            ):

                priority = (
                    "Critique"
                )

                action = (
                    "Appel immédiat"
                )

            actions.append(
                {
                    "client": client_name,
                    "segment": segment,
                    "days_since": (
                        days_since
                    ),
                    "priority": (
                        priority
                    ),
                    "action": action,
                    "revenue": customer[
                        "revenue"
                    ],
                }
            )

        actions.sort(
            key=lambda x: (
                x["priority"]
                == "Critique",
                x["priority"]
                == "Haute",
                x["revenue"],
            ),
            reverse=True,
        )

        return {
            "clients": len(
                memory.clients
            ),
            "suppliers": len(
                memory.suppliers
            ),
            "revenue": getattr(
                memory,
                "total_revenue",
                0,
            ),
            "commission": getattr(
                memory,
                "total_commission",
                0,
            ),
            "actions": actions[
                :10
            ],
        }