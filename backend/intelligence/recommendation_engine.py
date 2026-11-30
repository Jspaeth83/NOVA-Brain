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
            recommendations.append(
                {
                    "priority": 1,
                    "title": (
                        f"Relancer {client['client']}"
                    ),
                    "reason": (
                        f"{client['days_since']} jours sans commande"
                    ),
                    "confidence": min(
                        95,
                        50
                        + client.get(
                            "days_since",
                            0,
                        ) // 2,
                    ),
                    "impact": round(
                        client.get(
                            "revenue",
                            0,
                        )
                        * 0.15,
                        2,
                    ),
                }
            )

        for client in clients_potentiel:
            recommendations.append(
                {
                    "priority": 2,
                    "title": (
                        f"Développer {client['client']}"
                    ),
                    "reason": (
                        "Client potentiel identifié"
                    ),
                    "confidence": 82,
                    "impact": round(
                        client.get(
                            "revenue",
                            0,
                        )
                        * 0.20,
                        2,
                    ),
                }
            )

        recommendations.sort(
            key=lambda x: x["impact"],
            reverse=True,
        )

        return recommendations[:15]