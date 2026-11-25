class DocumentTypeClassifier:

    def classify(
        self,
        text: str,
    ) -> str:

        upper_text = text.upper()

        if "FACTURE" in upper_text:
            return "INVOICE"

        if "BON DE COMMANDE" in upper_text:
            return "ORDER"

        if "COMMANDE" in upper_text:
            return "ORDER"

        if "CONTRAT" in upper_text:
            return "CONTRACT"

        if "TARIF" in upper_text:
            return "PRICE_LIST"

        if "CATALOGUE" in upper_text:
            return "CATALOG"

        if "PROMOTION" in upper_text:
            return "PROMOTION"

        if "OFFRE" in upper_text:
            return "OFFER"

        return "UNKNOWN"