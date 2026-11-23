class ProductCandidateClassifier:

    def classify(
        self,
        candidate: str,
    ):

        text = (
            candidate.upper()
        )

        if (
            "AOC"
            in text
        ):

            return "APPELLATION"

        if (
            "SARL"
            in text
        ):

            return "COMPANY"

        if (
            "BLANC"
            in text
            or "ROSÉ"
            in text
            or "ROUGE"
            in text
        ):

            return "PRODUCT"

        return "OTHER"