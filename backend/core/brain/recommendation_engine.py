from collections import defaultdict


class RecommendationEngine:
    """
    Premier moteur de recommandations NOVA Brain.

    Transforme les données commerciales
    en actions prioritaires.
    """

    def generate(self, opportunities, limit=10):

        client_revenue = defaultdict(float)

        for opp in opportunities:

            client = opp.get("client", "")

            revenue = float(
                opp.get("revenue", 0)
            )

            client_revenue[client] += revenue

        recommendations = []

        max_revenue = max(
            client_revenue.values(),
            default=0,
        )

        for client, revenue in client_revenue.items():

            confidence = round(
                (revenue / max_revenue) * 100,
                1,
            )

            recommendations.append(
                {
                    "priority": round(
                        revenue,
                        2,
                    ),
                    "title": (
                        f"Développer {client}"
                    ),
                    "impact": round(
                        revenue * 0.1,
                        2,
                    ),
                    "confidence": confidence,
                    "action": (
                        "Prendre rendez-vous "
                        "et élargir le référencement"
                    ),
                }
            )

        recommendations.sort(
            key=lambda x: x["priority"],
            reverse=True,
        )

        return recommendations[:limit]