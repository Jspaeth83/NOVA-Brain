from collections import defaultdict


class ScoringEngine:
    """
    Premier moteur de scoring NOVA Brain.

    Classe les clients et fournisseurs
    selon le chiffre d'affaires généré.
    """

    def score_clients(self, opportunities):

        scores = defaultdict(float)

        for opp in opportunities:

            client = opp.get("client", "")
            revenue = float(
                opp.get("revenue", 0)
            )

            scores[client] += revenue

        ranking = []

        for client, revenue in scores.items():

            ranking.append(
                {
                    "name": client,
                    "revenue": round(
                        revenue,
                        2,
                    ),
                }
            )

        ranking.sort(
            key=lambda x: x["revenue"],
            reverse=True,
        )

        return ranking

    def score_suppliers(self, opportunities):

        scores = defaultdict(float)

        for opp in opportunities:

            supplier = opp.get(
                "supplier",
                "",
            )

            revenue = float(
                opp.get("revenue", 0)
            )

            scores[supplier] += revenue

        ranking = []

        for supplier, revenue in scores.items():

            ranking.append(
                {
                    "name": supplier,
                    "revenue": round(
                        revenue,
                        2,
                    ),
                }
            )

        ranking.sort(
            key=lambda x: x["revenue"],
            reverse=True,
        )

        return ranking