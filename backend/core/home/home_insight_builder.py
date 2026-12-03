class HomeInsightBuilder:

    def build(
        self,
        memory,
        sales=None,
    ):

        sales = sales or {}

        total_revenue = sales.get(
            "total_revenue",
            getattr(
                memory,
                "total_revenue",
                0,
            ),
        )

        total_commission = sales.get(
            "total_commission",
            getattr(
                memory,
                "total_commission",
                0,
            ),
        )

        risks = sales.get("risks", [])

        opportunities = sales.get(
            "opportunities",
            [],
        )

        insights = []

        if total_revenue > 0:

            insights.append(
                "Chiffre d'affaires reel "
                "identifie : "
                f"{total_revenue:,.2f} \u20ac"
            )

        if total_commission > 0:

            insights.append(
                "Commissions reelles "
                "identifiees : "
                f"{total_commission:,.2f} "
                f"\u20ac ({sales.get('commission_rate', 0):.2f} "
                "% du CA)"
            )

        clients = sales.get(
            "top_clients",
            [],
        )

        if clients:

            first = clients[0]

            insights.append(
                "Premier client : "
                f"{first.get('client', '')} "
                f"({first.get('revenue', 0):,.2f} "
                f"\u20ac, {first.get('share', 0):.1f} "
                "% du CA)"
            )

        suppliers = sales.get(
            "top_suppliers",
            [],
        )

        if suppliers:

            first = suppliers[0]

            insights.append(
                "Premier fournisseur : "
                f"{first.get('supplier', '')} "
                f"({first.get('revenue', 0):,.2f} "
                f"\u20ac, {first.get('share', 0):.1f} "
                "% du CA)"
            )

        if risks:

            insights.append(
                f"{len(risks)} risque(s) de "
                "dependance detecte(s)."
            )

        if opportunities:

            insights.append(
                f"{len(opportunities)} "
                "opportunite(s) reelle(s) "
                "detectee(s)."
            )

        if not insights:

            insights.append(
                "Importez un document "
                "metier pour lancer "
                "l'analyse."
            )

        health = 0

        if total_revenue > 0:

            health = 50

            health += min(
                30,
                len(opportunities) * 5,
            )

            critical = len(
                [
                    risk
                    for risk in risks
                    if risk.get("severity")
                    == "critique"
                ]
            )

            health -= min(30, critical * 10)

            health = max(
                0,
                min(100, health),
            )

        return {
            "headline": (
                "Voici ce qui merite "
                "votre attention."
            ),
            "transactions": sales.get(
                "transactions",
                0,
            ),
            "opportunities": len(
                opportunities
            ),
            "risks": len(risks),
            "revenue": total_revenue,
            "commission": total_commission,
            "insights": insights,
            "health_score": health,
        }
