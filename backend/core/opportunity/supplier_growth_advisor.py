class SupplierGrowthAdvisor:

    def advise(
        self,
        portfolio,
        score: float,
    ):

        actions = []

        if score < 80:

            actions.append(
                "Augmenter le nombre de produits actifs."
            )

        if (
            portfolio.total_potential_revenue
            < 20000
        ):

            actions.append(
                "Augmenter le potentiel de chiffre d'affaires."
            )

        if (
            portfolio.total_potential_commission
            < 3000
        ):

            actions.append(
                "Développer les produits à forte commission."
            )

        if not actions:

            actions.append(
                "Maintenir la stratégie actuelle."
            )

        return actions