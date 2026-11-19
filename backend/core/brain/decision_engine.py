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
    Premier moteur de décision NOVA Brain.
    Transforme des opportunités en actions prioritaires.
    """

    def analyze(self, opportunities: List[dict]) -> List[Recommendation]:

        recommendations: List[Recommendation] = []

        for item in opportunities:
            recommendations.append(
                Recommendation(
                    type=item.get("type", "opportunity"),
                    priority=item.get("priority", 0),
                    title=item.get("title", "Action"),
                    reason=item.get("reason", ""),
                    action=item.get("action", ""),
                    potential=float(item.get("potential", 0)),
                )
            )

        recommendations.sort(
            key=lambda x: (x.priority, x.potential),
            reverse=True,
        )

        return recommendations


if __name__ == "__main__":

    sample_data = [
        {
            "type": "client",
            "priority": 10,
            "title": "Client inactif",
            "reason": "Aucune commande depuis 90 jours",
            "action": "Appeler aujourd'hui",
            "potential": 5000,
        },
        {
            "type": "supplier",
            "priority": 7,
            "title": "Fournisseur en croissance",
            "reason": "Hausse des ventes sur le territoire",
            "action": "Prévoir une visite",
            "potential": 2500,
        },
    ]

    engine = DecisionEngine()

    results = engine.analyze(sample_data)

    print()
    print("===== NOVA BRAIN DECISION ENGINE =====")

    for result in results:
        print()
        print(f"Titre     : {result.title}")
        print(f"Priorité  : {result.priority}")
        print(f"Action    : {result.action}")
        print(f"Potentiel : {result.potential:.0f} €")

    print()