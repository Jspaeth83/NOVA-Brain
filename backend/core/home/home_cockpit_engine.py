from backend.intelligence.financial_intelligence import (
    FinancialIntelligence,
)

from backend.intelligence.supplier_intelligence import (
    SupplierIntelligence,
)

from backend.intelligence.territory_intelligence import (
    TerritoryIntelligence,
)

from backend.intelligence.market_intelligence import (
    MarketIntelligence,
)


class HomeCockpitEngine:

    def __init__(
        self,
    ):
        self.financial = (
            FinancialIntelligence()
        )

        self.suppliers = (
            SupplierIntelligence()
        )

        self.territories = (
            TerritoryIntelligence()
        )

        self.market = (
            MarketIntelligence()
        )

    def build(
        self,
        memory,
        fact_registry=None,
    ) -> dict:

        financial_data = {}

        if fact_registry:

            financial_data = (
                self.financial.analyze(
                    fact_registry
                )
            )

        supplier_data = (
            self.suppliers.analyze(
                memory
            )
        )

        territory_data = (
            self.territories.analyze(
                memory
            )
        )

        market_data = (
            self.market.analyze(
                memory
            )
        )

        return {
            "summary": {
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
                "orders": len(
                    memory.orders
                ),
                "invoices": len(
                    memory.invoices
                ),
            },
            "financial": (
                financial_data
            ),
            "suppliers": (
                supplier_data
            ),
            "territories": (
                territory_data
            ),
            "market": (
                market_data
            ),
            "top_clients": (
                memory.top_clients(
                    limit=10
                )
            ),
            "top_suppliers": (
                memory.top_suppliers(
                    limit=10
                )
            ),
            "opportunities": (
                memory.opportunities
            )[:20],
        }