from collections import defaultdict


class TerritoryIntelligence:

    def analyze(
        self,
        memory,
    ) -> dict:

        territories = (
            memory.territories
        )

        clients = (
            memory.clients
        )

        visits = (
            memory.visits
        )

        territory_stats = (
            defaultdict(
                lambda: {
                    "clients": 0,
                    "visits": 0,
                }
            )
        )

        for client in clients:

            territory = (
                client.get(
                    "territory",
                    "unknown",
                )
            )

            territory_stats[
                territory
            ][
                "clients"
            ] += 1

        for visit in visits:

            territory = (
                visit.get(
                    "territory",
                    "unknown",
                )
            )

            territory_stats[
                territory
            ][
                "visits"
            ] += 1

        analysis = []

        for (
            territory,
            stats,
        ) in territory_stats.items():

            analysis.append(
                {
                    "territory": (
                        territory
                    ),
                    "client_count": (
                        stats[
                            "clients"
                        ]
                    ),
                    "visit_count": (
                        stats[
                            "visits"
                        ]
                    ),
                }
            )

        analysis.sort(
            key=lambda x: (
                x[
                    "client_count"
                ]
            ),
            reverse=True,
        )

        return {
            "territory_count": len(
                territory_stats
            ),
            "territories": analysis,
        }