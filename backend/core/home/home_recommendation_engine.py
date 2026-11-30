class HomeRecommendationEngine:

    def build(
        self,
        cockpit,
    ) -> list:

        recommendations = []

        financial = cockpit.get(
            "financial",
            {},
        )

        achievement_rate = (
            financial.get(
                "achievement_rate",
                0,
            )
        )

        if (
            achievement_rate < 70
        ):
            recommendations.append(
                {
                    "priority": "high",
                    "title": (
                        "Accélérer le développement commercial"
                    ),
                    "description": (
                        "Le niveau d'atteinte des objectifs est faible."
                    ),
                }
            )

        opportunities = (
            cockpit.get(
                "opportunities",
                [],
            )
        )

        if len(
            opportunities
        ) > 0:

            recommendations.append(
                {
                    "priority": "high",
                    "title": (
                        "Traiter les opportunités identifiées"
                    ),
                    "description": (
                        f"{len(opportunities)} opportunités sont disponibles."
                    ),
                }
            )

        supplier_count = (
            cockpit.get(
                "suppliers",
                {},
            ).get(
                "supplier_count",
                0,
            )
        )

        if supplier_count < 3:

            recommendations.append(
                {
                    "priority": "medium",
                    "title": (
                        "Diversifier les fournisseurs"
                    ),
                    "description": (
                        "Le portefeuille fournisseurs semble limité."
                    ),
                }
            )

        market_risks = (
            cockpit.get(
                "market",
                {},
            ).get(
                "risks",
                [],
            )
        )

        for risk in market_risks:

            recommendations.append(
                {
                    "priority": (
                        risk.get(
                            "severity",
                            "medium",
                        )
                    ),
                    "title": (
                        "Risque détecté"
                    ),
                    "description": (
                        risk.get(
                            "message",
                            "",
                        )
                    ),
                }
            )

        return recommendations