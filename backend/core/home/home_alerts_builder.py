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
                        f"nécessitent une attention."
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
                        f"présentent un potentiel."
                    ),
                }
            )

        return alerts