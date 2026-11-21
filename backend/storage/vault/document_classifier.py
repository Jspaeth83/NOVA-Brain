class DocumentClassifier:

    RULES = {
        "PRICING": [
            "tarif",
            "pricing",
            "price",
            "prix",
        ],
        "PROMOTION": [
            "promo",
            "promotion",
            "offre",
        ],
        "CONTRACT": [
            "contrat",
            "mandat",
            "agreement",
        ],
        "CATALOGUE": [
            "catalogue",
            "catalog",
            "brochure",
        ],
        "PRESENTATION": [
            "presentation",
            "présentation",
        ],
        "EMAIL": [
            ".msg",
            ".eml",
        ],
    }

    def classify(
        self,
        filename: str,
    ):

        name = filename.lower()

        for (
            category,
            keywords,
        ) in self.RULES.items():

            for keyword in keywords:

                if keyword in name:

                    return category

        return "UNKNOWN"