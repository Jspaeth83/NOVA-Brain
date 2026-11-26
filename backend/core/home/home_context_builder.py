class HomeContextBuilder:

    def build(
        self,
        memory,
        analysis,
    ):

        return {

            "has_data": (
                len(memory.products) > 0
                or len(memory.suppliers) > 0
                or len(memory.invoices) > 0
                or len(memory.orders) > 0
            ),

            "products": len(
                memory.products
            ),

            "suppliers": len(
                memory.suppliers
            ),

            "clients": len(
                memory.clients
            ),

            "opportunities": len(
                memory.opportunities
            ),

            "recommendations": len(
                analysis.get(
                    "recommendations",
                    [],
                )
            ),

        }