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
                    "Bienvenue dans NOVA Brain"
                ),
                "message": (
                    "Aucune donnée métier n'a "
                    "encore été identifiée. "
                    "Importez vos premiers "
                    "documents pour démarrer."
                ),
                "metrics": {},
            }

        opportunities = len(
            memory.opportunities
        )

        risks = len(
            analysis.get(
                "clients_risque",
                [],
            )
        )

        recommendations = len(
            analysis.get(
                "recommendations",
                [],
            )
        )

        revenue = (
            memory.total_revenue
        )

        commission = (
            memory.total_commission
        )

        return {
            "title": (
                "Vue d'ensemble commerciale"
            ),
            "message": (
                f"J'ai identifié "
                f"{opportunities} opportunité(s), "
                f"{risks} risque(s) et "
                f"{recommendations} "
                f"recommandation(s)."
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
                "opportunities": (
                    opportunities
                ),
                "revenue": revenue,
                "commission": (
                    commission
                ),
            },
            "top_clients": (
                memory.top_clients(
                    limit=5
                )
            ),
            "top_suppliers": (
                memory.top_suppliers(
                    limit=5
                )
            ),
        }