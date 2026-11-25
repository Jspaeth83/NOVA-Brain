from collections import defaultdict


class OpportunityEngine:
    """
    NOVA Brain Opportunity Engine.

    Détecte les opportunités commerciales
    à partir de la mémoire métier.
    """

    def top_clients(
        self,
        opportunities,
        limit=10,
    ):

        revenue_by_client = defaultdict(float)

        for opp in opportunities:

            revenue_by_client[
                opp["client"]
            ] += float(
                opp.get(
                    "revenue",
                    0,
                )
            )

        results = []

        for client, revenue in (
            revenue_by_client.items()
        ):

            results.append(
                {
                    "type": "client",
                    "client": client,
                    "revenue": round(
                        revenue,
                        2,
                    ),
                    "title": (
                        f"Développer {client}"
                    ),
                    "action": (
                        "Augmenter le chiffre d'affaires"
                    ),
                    "priority": 5,
                    "potential": revenue
                    * 0.15,
                }
            )

        results.sort(
            key=lambda x: x[
                "potential"
            ],
            reverse=True,
        )

        return results[:limit]

    def top_suppliers(
        self,
        opportunities,
        limit=10,
    ):

        revenue_by_supplier = (
            defaultdict(float)
        )

        for opp in opportunities:

            revenue_by_supplier[
                opp["supplier"]
            ] += float(
                opp.get(
                    "revenue",
                    0,
                )
            )

        results = []

        for supplier, revenue in (
            revenue_by_supplier.items()
        ):

            results.append(
                {
                    "type": "supplier",
                    "supplier": supplier,
                    "revenue": round(
                        revenue,
                        2,
                    ),
                    "title": (
                        f"Renforcer {supplier}"
                    ),
                    "action": (
                        "Développer le partenariat"
                    ),
                    "priority": 4,
                    "potential": revenue
                    * 0.10,
                }
            )

        results.sort(
            key=lambda x: x[
                "potential"
            ],
            reverse=True,
        )

        return results[:limit]

    def build(
        self,
        memory,
    ):

        opportunities = []

        opportunities.extend(
            self.top_clients(
                memory.opportunities
            )
        )

        opportunities.extend(
            self.top_suppliers(
                memory.opportunities
            )
        )

        opportunities.sort(
            key=lambda x: (
                x["priority"],
                x["potential"],
            ),
            reverse=True,
        )

        return opportunities