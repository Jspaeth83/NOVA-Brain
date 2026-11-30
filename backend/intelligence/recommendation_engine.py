class RecommendationEngine:

    def generate(
        self,
        clients_risque,
        clients_potentiel,
        market_signals,
        seasonality_signals,
        weather_signals,
        competitive_signals,
    ):

        recommendations = []

        for client in clients_risque:

            client_name = client.get(
                "client"
            )

            if not client_name:
                continue

            days_since = client.get(
                "days_since",
                0,
            )

            recommendations.append(
                {
                    "priority": 1,
                    "title": (
                        f"Relancer {client_name}"
                    ),
                    "reason": (
                        f"{days_since} jours sans commande"
                    ),
                    "confidence": client.get(
                        "score",
                        0,
                    ),
                    "impact": client.get(
                        "revenue",
                        0,
                    ),
                }
            )

        for client in clients_potentiel:

            client_name = client.get(
                "client"
            )

            if not client_name:
                continue

            recommendations.append(
                {
                    "priority": 2,
                    "title": (
                        f"Développer {client_name}"
                    ),
                    "reason": (
                        "Potentiel commercial identifié"
                    ),
                    "confidence": client.get(
                        "score",
                        0,
                    ),
                    "impact": client.get(
                        "revenue",
                        0,
                    ),
                }
            )

        recommendations.sort(
            key=lambda x: (
                x.get(
                    "impact",
                    0,
                )
            ),
            reverse=True,
        )

        return recommendations[:15]