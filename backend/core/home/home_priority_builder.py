class HomePriorityBuilder:

    def build(
        self,
        analysis,
    ):

        priority = (
            analysis.get(
                "priorite_1"
            )
        )

        recommendations = (
            analysis.get(
                "recommendations",
                [],
            )
        )

        risks = (
            analysis.get(
                "clients_risque",
                [],
            )
        )

        opportunities = (
            analysis.get(
                "opportunities",
                [],
            )
        )

        if priority:

            return {
                "title": (
                    priority.get(
                        "title",
                        "",
                    )
                ),
                "message": (
                    priority.get(
                        "reason",
                        "",
                    )
                ),
                "impact": (
                    priority.get(
                        "impact",
                        0,
                    )
                ),
                "source": (
                    "analysis"
                ),
            }

        if opportunities:

            first = (
                opportunities[0]
            )

            return {
                "title": (
                    "Traiter l'opportunité prioritaire"
                ),
                "message": (
                    first.get(
                        "title",
                        "Une opportunité nécessite votre attention.",
                    )
                ),
                "impact": 80,
                "source": (
                    "opportunity"
                ),
            }

        if risks:

            return {
                "title": (
                    "Réduire les risques clients"
                ),
                "message": (
                    f"{len(risks)} risque(s) "
                    "identifié(s) nécessitent une analyse."
                ),
                "impact": 70,
                "source": (
                    "risk"
                ),
            }

        if recommendations:

            return {
                "title": (
                    "Appliquer les recommandations NOVA"
                ),
                "message": (
                    f"{len(recommendations)} recommandation(s) "
                    "sont disponibles."
                ),
                "impact": 60,
                "source": (
                    "recommendation"
                ),
            }

        return {
            "title": (
                "Poursuivre l'analyse commerciale"
            ),
            "message": (
                "NOVA continue d'analyser "
                "les informations disponibles."
            ),
            "impact": 0,
            "source": (
                "system"
            ),
        }