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

        for client in clients_risque[:3]:

            recommendations.append(
                {
                    "priority": 1,
                    "title": (
                        f"Relancer "
                        f"{client['client']}"
                    ),
                    "reason": (
                        f"{client['days_since']} "
                        f"jours sans commande"
                    ),
                    "confidence": 90,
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

        for client in clients_potentiel[:3]:

            recommendations.append(
                {
                    "priority": 2,
                    "title": (
                        f"Développer "
                        f"{client['client']}"
                    ),
                    "reason": (
                        "Client potentiel "
                        "identifié"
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

        for signal in market_signals[:2]:

            recommendations.append(
                {
                    "priority": 3,
                    "title": signal[
                        "title"
                    ],
                    "reason": (
                        "Tendance marché"
                    ),
                    "confidence": 75,
                    "impact": 2500,
                }
            )

        recommendations.sort(
            key=lambda x: x["impact"],
            reverse=True,
        )

        return recommendations[:10]