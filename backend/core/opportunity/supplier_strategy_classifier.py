class SupplierStrategyClassifier:

    def classify(
        self,
        portfolio_score: float,
    ) -> str:

        if portfolio_score >= 80:

            return (
                "DEVELOPPER"
            )

        if portfolio_score >= 40:

            return (
                "MAINTENIR"
            )

        if portfolio_score >= 15:

            return (
                "SURVEILLER"
            )

        return (
            "SORTIR"
        )