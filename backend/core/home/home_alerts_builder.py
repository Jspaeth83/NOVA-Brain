class HomeAlertsBuilder:

    def build(
        self,
        analysis,
    ):

        alerts = []

        risk_count = len(
            analysis.get(
                "clients_risque",
                [],
            )
        )

        if risk_count > 0:

            alerts.append(
                {
                    "level": "warning",
                    "title": (
                        "Clients à risque"
                    ),
                    "message": (
                        f"{risk_count} client(s) "
                        "nécessitent une attention."
                    ),
                }
            )

        opportunity_count = len(
            analysis.get(
                "clients_potentiel",
                [],
            )
        )

        if opportunity_count > 0:

            alerts.append(
                {
                    "level": "success",
                    "title": (
                        "Potentiel identifié"
                    ),
                    "message": (
                        f"{opportunity_count} client(s) "
                        "présentent un potentiel."
                    ),
                }
            )

        recommendations = len(
            analysis.get(
                "recommendations",
                [],
            )
        )

        if recommendations > 5:

            alerts.append(
                {
                    "level": "info",
                    "title": (
                        "Actions recommandées"
                    ),
                    "message": (
                        f"{recommendations} actions "
                        "sont proposées par NOVA."
                    ),
                }
            )

        opportunities = len(
            analysis.get(
                "opportunities",
                [],
            )
        )

        if opportunities == 0:

            alerts.append(
                {
                    "level": "warning",
                    "title": (
                        "Pipeline faible"
                    ),
                    "message": (
                        "Aucune opportunité majeure "
                        "n'est actuellement détectée."
                    ),
                }
            )

        market_risks = (
            analysis.get(
                "market_risks",
                [],
            )
        )

        for risk in market_risks[:3]:

            alerts.append(
                {
                    "level": "danger",
                    "title": (
                        "Risque marché"
                    ),
                    "message": (
                        risk.get(
                            "message",
                            "",
                        )
                    ),
                }
            )

        return alerts[:10]