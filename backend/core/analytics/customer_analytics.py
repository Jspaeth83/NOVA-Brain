from collections import defaultdict


class CustomerAnalytics:

    def analyze(
        self,
        opportunities,
    ):

        clients = {}

        revenue_by_client = defaultdict(
            float
        )

        orders_by_client = defaultdict(
            int
        )

        for opp in opportunities:

            client = opp.get(
                "client",
                "",
            )

            revenue = float(
                opp.get(
                    "revenue",
                    0,
                )
            )

            revenue_by_client[
                client
            ] += revenue

            orders_by_client[
                client
            ] += 1

        total_revenue = sum(
            revenue_by_client.values()
        )

        for client in (
            revenue_by_client.keys()
        ):

            revenue = (
                revenue_by_client[
                    client
                ]
            )

            orders = (
                orders_by_client[
                    client
                ]
            )

            average_order = (
                revenue / orders
                if orders > 0
                else 0
            )

            share = (
                revenue
                / total_revenue
                * 100
                if total_revenue > 0
                else 0
            )

            clients[client] = {

                "client": client,

                "revenue": round(
                    revenue,
                    2,
                ),

                "orders": orders,

                "average_order": round(
                    average_order,
                    2,
                ),

                "share": round(
                    share,
                    2,
                ),

            }

        return sorted(
            clients.values(),
            key=lambda x: x[
                "revenue"
            ],
            reverse=True,
        )