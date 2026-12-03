class HomeAlertsBuilder:

    def build(
        self,
        analysis,
        sales=None,
    ):

        sales = sales or {}

        alerts = []

        for risk in sales.get("risks", [])[:5]:

            alerts.append(
                {
                    "level": (
                        "danger"
                        if risk.get("severity")
                        == "critique"
                        else "warning"
                    ),
                    "title": risk.get(
                        "title",
                        "",
                    ),
                    "message": risk.get(
                        "detail",
                        "",
                    ),
                }
            )

        if not sales.get("has_dates"):

            alerts.append(
                {
                    "level": "info",
                    "title": (
                        "Analyse temporelle "
                        "indisponible"
                    ),
                    "message": (
                        "Les documents importes "
                        "ne contiennent pas de "
                        "colonne de date : les "
                        "clients inactifs et les "
                        "croissances fournisseurs "
                        "ne peuvent pas etre "
                        "calcules."
                    ),
                }
            )

        if not sales.get("transactions"):

            alerts.append(
                {
                    "level": "info",
                    "title": (
                        "Aucune vente identifiee"
                    ),
                    "message": (
                        "Importez un classeur "
                        "contenant les colonnes "
                        "Client, Fournisseur, "
                        "CA brut et Commission."
                    ),
                }
            )

        if not alerts:

            alerts.append(
                {
                    "level": "success",
                    "title": (
                        "Aucun risque detecte"
                    ),
                    "message": (
                        "La repartition du CA "
                        "ne presente pas de "
                        "dependance majeure."
                    ),
                }
            )

        return alerts[:10]
