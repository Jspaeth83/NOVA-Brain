class HomeScoreboardBuilder:

    def build(
        self,
        memory,
        analysis,
    ):

        return {

            "clients": len(
                memory.clients
            ),

            "suppliers": len(
                memory.suppliers
            ),

            "products": len(
                memory.products
            ),

            "opportunities": len(
                memory.opportunities
            ),

            "revenue": getattr(
                memory,
                "total_revenue",
                0,
            ),

            "commission": getattr(
                memory,
                "total_commission",
                0,
            ),

            "recommendations": len(
                analysis.get(
                    "recommendations",
                    [],
                )
            ),

            "risks": len(
                analysis.get(
                    "clients_risque",
                    [],
                )
            ),

        }