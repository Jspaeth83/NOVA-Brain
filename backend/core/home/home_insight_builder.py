class HomeInsightBuilder:

    def build(
        self,
        memory,
        analysis,
    ):

        opportunities = len(
            memory.opportunities
        )

        recommendations = len(
            analysis.get(
                "recommendations",
                [],
            )
        )

        risks = len(
            analysis.get(
                "clients_risque",
                [],
            )
        )

        revenue = (
            memory.total_revenue
        )

        commission = (
            memory.total_commission
        )

        insights = []

        if opportunities > 0:
            insights.append(
                f"{opportunities} opportunité(s) commerciale(s) détectée(s)."
            )

        if risks > 0:
            insights.append(
                f"{risks} risque(s) client identifié(s)."
            )

        if recommendations > 0:
            insights.append(
                f"{recommendations} recommandation(s) prioritaire(s) disponible(s)."
            )

        if revenue > 0:
            insights.append(
                f"Chiffre d'affaires identifié : {revenue:,.2f} €"
            )

        if commission > 0:
            insights.append(
                f"Commission identifiée : {commission:,.2f} €"
            )

        if not insights:
            insights.append(
                "Les premières analyses sont en cours de construction."
            )

        return {
            "headline": (
                "Voici ce qui mérite votre attention."
            ),
            "opportunities": opportunities,
            "recommendations": recommendations,
            "risks": risks,
            "revenue": revenue,
            "commission": commission,
            "insights": insights,
            "health_score": min(
                100,
                (
                    opportunities * 5
                    + recommendations * 3
                    - risks * 2
                ),
            ),
        }