class SupplierRanking:

    def rank(
        self,
        supplier_scores: list,
    ):

        return sorted(
            supplier_scores,
            key=lambda item: item["score"],
            reverse=True,
        )