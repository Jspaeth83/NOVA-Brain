from collections import defaultdict


class OpportunityEngine:
    """
    Détecte les principales opportunités
    commerciales à partir du chiffre d'affaires.
    """

    def top_clients(self, opportunities, limit=10):

        revenue_by_client = defaultdict(float)

        for opp in opportunities:

            revenue_by_client[
                opp["client"]
            ] += float(
                opp["revenue"]
            )

        results = []

        for client, revenue in (
            revenue_by_client.items()
        ):

            results.append(
                {
                    "client": client,
                    "revenue": round(
                        revenue,
                        2,
                    ),
                    "action": "Développer",
                }
            )

        results.sort(
            key=lambda x: x["revenue"],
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
                opp["revenue"]
            )

        results = []

        for supplier, revenue in (
            revenue_by_supplier.items()
        ):

            results.append(
                {
                    "supplier": supplier,
                    "revenue": round(
                        revenue,
                        2,
                    ),
                    "action": "Renforcer",
                }
            )

        results.sort(
            key=lambda x: x["revenue"],
            reverse=True,
        )

        return results[:limit]