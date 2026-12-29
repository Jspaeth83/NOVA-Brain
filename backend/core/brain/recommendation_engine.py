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
            potential = getattr(recommendation, "potential", None)
            commission = getattr(recommendation, "commission", None)
            confidence = getattr(recommendation, "confidence", None)

            if priority >= 8:
                urgency = "Critique"

            elif priority >= 6:
                urgency = "Haute"

            elif priority >= 4:
                urgency = "Moyenne"

            else:
                urgency = "Normale"

            results.append(
                {
                    "title": title,
                    "priority": priority,
                    "urgency": urgency,
                    "potential_revenue": (
                        round(potential, 2)
                        if isinstance(potential, (int, float))
                        else None
                    ),
                    "estimated_commission": (
                        round(commission, 2)
                        if isinstance(commission, (int, float))
                        else None
                    ),
                    "confidence": confidence,
                    "action": recommendation.action,
                    "reason": recommendation.reason,
                }
            )

        return sorted(
            results,
            key=lambda x: (
                x["priority"],
                x["potential_revenue"] or 0,
            ),
            reverse=True,
        )
