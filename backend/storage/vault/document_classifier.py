from pathlib import Path


class DocumentClassifier:

    def classify(
        self,
        file_path: str,
    ):

        filename = (
            Path(
                file_path
            ).name.upper()
        )

        if (
            "FACTURE"
            in filename
        ):

            return "INVOICE"

        if (
            "COMMANDE"
            in filename
        ):

            return "ORDER"

        if (
            "CONTRAT"
            in filename
        ):

            return "CONTRACT"

        if (
            "TARIF"
            in filename
        ):

            return "PRICE_LIST"

        if (
            "CATALOGUE"
            in filename
        ):

            return "CATALOG"

        if (
            "OFFRE"
            in filename
        ):

            return "OFFER"

        return "UNKNOWN"