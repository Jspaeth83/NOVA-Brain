class HomePriorityBuilder:

    def build(
        self,
        analysis,
        sales=None,
    ):

        sales = sales or {}

        opportunities = (
            sales.get("opportunities", [])
        )

        if opportunities:

            best = max(
                opportunities,
                key=lambda item: item.get(
                    "impact",
                    0,
                ),
            )

            return {
                "title": best.get("title", ""),
                "message": best.get(
                    "detail",
                    "",
                ),
                "impact": best.get(
                    "impact",
                    0,
                ),
                "source": "opportunity",
            }

        priority = analysis.get("priorite_1")

        if priority:

            return {
                "title": priority.get(
                    "title",
                    "",
                ),
                "message": priority.get(
                    "reason",
                    "",
                ),
                "impact": priority.get(
                    "impact",
                    0,
                ),
                "source": "analysis",
            }

        return {
            "title": (
                "Poursuivre l'analyse "
                "commerciale"
            ),
            "message": (
                "Importez de nouveaux "
                "documents pour enrichir la "
                "memoire metier."
            ),
            "impact": 0,
            "source": "system",
        }
