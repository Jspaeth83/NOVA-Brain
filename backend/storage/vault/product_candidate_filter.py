class ProductCandidateFilter:

    EXCLUDED_TERMS = {
        "SARL",
        "TARIF",
        "HT",
        "CAVE",
        "EMAIL",
        "TEL",
        "TÉL",
    }

    def filter(
        self,
        candidates: list,
    ):

        results = []

        for candidate in candidates:

            candidate_upper = (
                candidate.upper()
            )

            excluded = False

            for term in (
                self.EXCLUDED_TERMS
            ):

                if (
                    term
                    in candidate_upper
                ):

                    excluded = True
                    break

            if not excluded:

                results.append(
                    candidate
                )

        return sorted(
            results
        )