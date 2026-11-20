class RecommendationEngine:

    def generate(
        self,
        market_signals,
        seasonality_signals,
        weather_signals,
        competitive_signals,
    ):

        recommendations = []

        recommendations.append(
            {
                "priority": 1,
                "title": (
                    "Développer Sir Chill Gin"
                ),
                "reason": (
                    "Croissance du premium "
                    "et saison favorable"
                ),
                "confidence": 84,
                "impact": 5000,
            }
        )

        recommendations.append(
            {
                "priority": 2,
                "title": (
                    "Préparer les foires aux vins"
                ),
                "reason": (
                    "Saisonnalité détectée"
                ),
                "confidence": 92,
                "impact": 8000,
            }
        )

        recommendations.append(
            {
                "priority": 3,
                "title": (
                    "Développer les terrasses CHR"
                ),
                "reason": (
                    "Conditions météo favorables"
                ),
                "confidence": 76,
                "impact": 3000,
            }
        )

        return recommendations