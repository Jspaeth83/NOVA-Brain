from collections import defaultdict
from datetime import datetime


class CustomerTimeline:

    def analyze(self, opportunities):

        timeline = {}

        last_order = defaultdict(list)

        for opp in opportunities:

            client = opp.get(
                "client",
                ""
            )

            order_date = opp.get(
                "date",
                ""
            )

            if (
                not client
                or not order_date
            ):
                continue

            try:

                parsed_date = (
                    datetime.fromisoformat(
                        str(order_date)
                    )
                )

                last_order[
                    client
                ].append(
                    parsed_date
                )

            except Exception:
                continue

        now = datetime.now()

        for (
            client,
            dates
        ) in last_order.items():

            last_date = max(
                dates
            )

            days_since = (
                now
                - last_date
            ).days

            timeline[
                client
            ] = {
                "client": client,
                "last_order": (
                    last_date.strftime(
                        "%Y-%m-%d"
                    )
                ),
                "days_since_order": (
                    days_since
                ),
            }

        return timeline