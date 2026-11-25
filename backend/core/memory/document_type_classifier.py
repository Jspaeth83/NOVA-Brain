class DocumentTypeClassifier:

    def classify(
        self,
        text: str,
    ) -> str:

        upper_text = text.upper()

        supplier_keywords = [
            "SARL",
            "SAS",
            "EURL",
            "EARL",
            "DISTILLERY",
            "DISTILLING",
            "DOMAINES",
            "DOMAINE",
            "CHATEAU",
            "MAISON",
        ]

        for keyword in supplier_keywords:

            if keyword in upper_text:
                return "SUPPLIER"

        if (
            "TARIF" in upper_text
            or "PRIX" in upper_text
            or "PVC" in upper_text
            or "HT" in upper_text
            or "TTC" in upper_text
        ):
            return "PRICE_LIST"

        if (
            "BON DE COMMANDE" in upper_text
            or "COMMANDE" in upper_text
        ):
            return "ORDER"

        if (
            "COMMISSION"
            in upper_text
        ):
            return "COMMISSION"

        if (
            "CONTRAT"
            in upper_text
        ):
            return "CONTRACT"

        if (
            "OFFRE"
            in upper_text
            or "PROMOTION"
            in upper_text
        ):
            return "OFFER"

        return "UNKNOWN"
