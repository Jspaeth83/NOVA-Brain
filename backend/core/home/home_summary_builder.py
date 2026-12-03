class HomeSummaryBuilder:

    def build(
        self,
        memory,
        analysis,
    ):

        has_business_data = any(
            [
                len(memory.clients) > 0,
                len(memory.suppliers) > 0,
                len(memory.products) > 0,
                len(memory.orders) > 0,
                len(memory.invoices) > 0,
            ]
        )

        if not has_business_data:

            return {
                "title": (
                    "Bienvenue dans NOVA "
                    "Brain"
                ),
                "message": (
                    "Aucune donnee metier "
                    "n'a encore ete "
                    "identifiee. Importez vos "
                    "premiers documents pour "
                    "demarrer."
                ),
                "metrics": {},
            }

        revenue = memory.total_revenue

        commission = (
            memory.total_commission
        )

        sales_count = len(
            getattr(memory, "sales", [])
        )

        return {
            "title": (
                "Vue d'ensemble commerciale"
            ),
            "message": (
                f"{sales_count} ligne(s) de "
                f"vente analysee(s) : "
                f"{revenue:,.2f} \u20ac de CA et "
                f"{commission:,.2f} \u20ac de "
                "commissions."
            ),
            "metrics": {
                "clients": len(
                    memory.clients
                ),
                "suppliers": len(
                    memory.suppliers
                ),
                "products": len(
                    memory.products
                ),
                "orders": len(
                    memory.orders
                ),
                "invoices": len(
                    memory.invoices
                ),
                "sales": sales_count,
                "revenue": revenue,
                "commission": commission,
            },
            "top_clients": (
                memory.top_clients(limit=5)
            ),
            "top_suppliers": (
                memory.top_suppliers(
                    limit=5
                )
            ),
        }
