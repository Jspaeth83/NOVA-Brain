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
                        f"Relancer "
                        f"{client['client']}"
                    ),
                    "reason": (
                        f"{client['days_since']} "
                        f"jours sans commande"
                    ),
                    "confidence": min(
                        95,
                        50
                        + client.get(
                            "days_since",
                            0,
                        )
                        // 2,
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

        for signal in market_signals:

            title = signal["title"]

            recommendation_title = title

            if (
                "gin"
                in title.lower()
            ):

                recommendation_title = (
                    "Développer "
                    "Sir Chill Gin"
                )

            elif (
                "foire"
                in title.lower()
                or "vin"
                in title.lower()
            ):

                recommendation_title = (
                    "Développer "
                    "Barateau & Lafon"
                )

            elif (
                "chr"
                in title.lower()
            ):

                recommendation_title = (
                    "Développer "
                    "Ouche Nanon"
                )

            recommendations.append(
                {
                    "priority": 3,
                    "title":
                    recommendation_title,
                    "reason": title,
                    "confidence": 75,
                    "impact": 2500,
                }
            )

        for signal in seasonality_signals:

            recommendations.append(
                {
                    "priority": 4,
                    "title": (
                        signal["title"]
                    ),
                    "reason": (
                        "Saisonnalité"
                    ),
                    "confidence": 80,
                    "impact": 3000,
                }
            )

        for signal in weather_signals:

            title = signal["title"]

            recommendations.append(
                {
                    "priority": 5,
                    "title": title,
                    "reason": (
                        "Conditions météo"
                    ),
                    "confidence": 70,
                    "impact": 1800,
                }
            )

        for signal in competitive_signals:

            recommendations.append(
                {
                    "priority": 6,
                    "title": (
                        signal["title"]
                    ),
                    "reason": (
                        "Veille "
                        "concurrentielle"
                    ),
                    "confidence": 72,
                    "impact": 2200,
                }
            )

        recommendations.sort(
            key=lambda x: x["impact"],
            reverse=True,
        )

        return recommendations[:15]