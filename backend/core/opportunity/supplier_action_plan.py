class SupplierActionPlan:

    def build(
        self,
        portfolio,
        score: float,
        strategy: str,
    ):

        actions = []

        if strategy == "DEVELOPPER":

            actions.append(
                "Augmenter la fréquence des visites."
            )

            actions.append(
                "Développer les clients existants."
            )

        elif strategy == "MAINTENIR":

            actions.append(
                "Maintenir la présence commerciale."
            )

            actions.append(
                "Identifier de nouveaux produits."
            )

        elif strategy == "SURVEILLER":

            actions.append(
                "Analyser les causes de sous-performance."
            )

            actions.append(
                "Tester de nouvelles opportunités."
            )

        else:

            actions.append(
                "Réduire les efforts commerciaux."
            )

            actions.append(
                "Réévaluer le partenariat."
            )

        return actions