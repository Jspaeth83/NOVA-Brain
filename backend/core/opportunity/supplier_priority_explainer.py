class SupplierPriorityExplainer:

    def explain(
        self,
        portfolio,
    ):

        return (
            f"{portfolio.supplier_name} possède "
            f"{portfolio.total_products} produit(s), "
            f"un potentiel de CA de "
            f"{portfolio.total_potential_revenue:.2f} € "
            f"et un potentiel de commission de "
            f"{portfolio.total_potential_commission:.2f} €."
        )