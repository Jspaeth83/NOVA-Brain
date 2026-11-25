class RecommendationEngine:
    """
    NOVA Brain Recommendation Engine.

    Transforme les décisions priorisées
    en recommandations commerciales actionnables.
    """

    def generate(
        self,
        recommendations,
        limit=10,
    ):

        results = []

        for recommendation in recommendations[:limit]:

            title = recommendation.title
            priority = recommendation.priority
            potential = round(
                recommendation.potential,
                2,
            )

            if priority >= 8:
                urgency = "Critique"

            elif priority >= 6:
                urgency = "Haute"

            elif priority >= 4:
                urgency = "Moyenne"

            else:
                urgency = "Normale"

            estimated_commission = round(
                potential * 0.15,
                2,
            )

            results.append(
                {
                    "title": title,
                    "priority": priority,
                    "urgency": urgency,
                    "potential_revenue": potential,
                    "estimated_commission": (
                        estimated_commission
                    ),
                    "confidence": min(
                        100,
                        max(
                            50,
                            50 + (priority * 5),
                        ),
                    ),
                    "action": recommendation.action,
                    "reason": recommendation.reason,
                }
            )

        return sorted(
            results,
            key=lambda x: (
                x["priority"],
                x["potential_revenue"],
            ),
            reverse=True,
        )


if __name__ == "__main__":

    from dataclasses import dataclass

    @dataclass
    class Recommendation:

        type: str
        priority: int
        title: str
        reason: str
        action: str
        potential: float

    sample = [
        Recommendation(
            type="client",
            priority=9,
            title="Développer Leclerc Colmar",
            reason="Client à fort potentiel",
            action="Prendre rendez-vous",
            potential=12000,
        ),
        Recommendation(
            type="supplier",
            priority=6,
            title="Renforcer Sir Chill",
            reason="Croissance du fournisseur",
            action="Construire un plan d'animation",
            potential=5000,
        ),
    ]

    engine = RecommendationEngine()

    results = engine.generate(
        sample
    )

    print()
    print(
        "===== NOVA RECOMMENDATIONS ====="
    )

    for item in results:

        print()
        print(
            f"{item['title']}"
        )
        print(
            f"Priorité : {item['priority']}"
        )
        print(
            f"Potentiel : {item['potential_revenue']} €"
        )
        print(
            f"Commission estimée : {item['estimated_commission']} €"
        )

    print()