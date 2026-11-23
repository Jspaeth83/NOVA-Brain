class DomainCandidateClassifier:

    KEYWORDS = [
        "DOMAINE",
        "CHATEAU",
        "CHÂTEAU",
        "MAISON",
        "CAVE",
    ]

    def classify(
        self,
        candidate: str,
    ):

        text = candidate.upper()

        for keyword in (
            self.KEYWORDS
        ):

            if keyword in text:

                return "DOMAIN"

        return "UNKNOWN"