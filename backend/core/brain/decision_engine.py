from dataclasses import dataclass
from typing import List


@dataclass
class Recommendation:

    type: str
    priority: int
    title: str
    reason: str
    action: str
    potential: float


class DecisionEngine:
    """
    NOVA Brain Decision Engine.

    Transforme les opportunités
    en décisions commerciales priorisées.
    """

    def analyze(
        self,
        opportunities: List[dict],
    ) -> List[Recommendation]:

        recommendations: List[
            Recommendation
        ] = []

        for item in opportunities:

            potential = float(
                item.get(
                    "potential",
                    0,
                )
            )

            priority = int(
                item.get(
                    "priority",
                    0,
                )
            )

            action = item.get(
                "action",
                ""
            )

            title = item.get(
                "title",
                "Action"
            )

            reason = item.get(
                "reason",
                ""
            )

            opportunity_type = item.get(
                "type",
                "opportunity"
            )

            if potential > 10000:
                priority += 3

            elif potential > 5000:
                priority += 2

            elif potential > 1000:
                priority += 1

            recommendations.append(
                Recommendation(
                    type=opportunity_type,
                    priority=priority,
                    title=title,
                    reason=reason,
                    action=action,
                    potential=potential,
                )
            )

        recommendations.sort(
            key=lambda x: (
                x.priority,
                x.potential,
            ),
            reverse=True,
        )

        return recommendations


if __name__ == "__main__":

    sample = [
        {
            "type": "client",
            "title": "Développer Leclerc",
            "action": "Prendre rendez-vous",
            "priority": 5,
            "potential": 12000,
        },
        {
            "type": "supplier",
            "title": "Renforcer Sir Chill",
            "action": "Proposer un plan annuel",
            "priority": 4,
            "potential": 4500,
        },
    ]

    engine = DecisionEngine()

    results = engine.analyze(
        sample
    )

    print()
    print(
        "===== NOVA DECISION ENGINE ====="
    )

    for result in results:

        print()

        print(
            f"Titre : {result.title}"
        )

        print(
            f"Priorité : {result.priority}"
        )

        print(
            f"Potentiel : {result.potential:.2f} €"
        )

        print(
            f"Action : {result.action}"
        )

    print()