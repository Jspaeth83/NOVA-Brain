class HomePriorityBuilder:

    def build(
        self,
        analysis,
    ):

        priority = analysis.get(
            "priorite_1"
        )

        if not priority:

            return {
                "title": (
                    "Aucune priorité identifiée"
                ),
                "message": (
                    "NOVA poursuit son analyse."
                ),
                "impact": 0,
            }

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
        }