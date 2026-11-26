class HomeSummaryBuilder:

    def build(
        self,
        memory,
        analysis,
    ):

        opportunities = len(
            memory.opportunities
        )

        risks = len(
            analysis.get(
                "clients_risque",
                [],
            )
        )

        recommendations = len(
            analysis.get(
                "recommendations",
                [],
            )
        )

        return {
            "title": (
                "Bienvenue dans NOVA Brain"
            ),
            "message": (
                f"J'ai identifié "
                f"{opportunities} opportunité(s), "
                f"{risks} risque(s) "
                f"et {recommendations} "
                f"recommandation(s)."
            ),
        }