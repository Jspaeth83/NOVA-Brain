from typing import Any
from typing import Dict
from typing import List

from backend.core.memory.sales_ledger import (
    SalesLedger,
)


class SalesAnalytics:

    def __init__(self):

        self.ledger = SalesLedger()

    def analyze(
        self,
        memory,
    ) -> Dict[str, Any]:

        self.ledger = SalesLedger()

        self.ledger.add_many(
            getattr(memory, "sales", [])
        )

        clients = (
            self.ledger.revenue_by_client()
        )

        suppliers = (
            self.ledger.revenue_by_supplier()
        )

        return {
            "sales": self.ledger.summary(),
            "top_clients": (
                self.ledger.top_clients(limit=10)
            ),
            "top_suppliers": (
                self.ledger.top_suppliers(
                    limit=10
                )
            ),
            "supplier_dependency": (
                self.ledger
                .supplier_dependency()
            ),
            "concentration_client": (
                self.ledger
                .concentration_client()
            ),
            "revenue_by_period": (
                self.ledger.revenue_by_period()
            ),
            "concentration": (
                self._concentration(
                    clients,
                    suppliers,
                )
            ),
        }

    def _concentration(
        self,
        clients: Dict[str, float],
        suppliers: Dict[str, float],
    ) -> Dict[str, Any]:

        total = self.ledger.total_revenue()

        def share(
            values: Dict[str, float],
            count: int,
        ) -> float:

            if total <= 0:
                return 0.0

            top = sorted(
                values.values(),
                reverse=True,
            )[:count]

            return round(
                sum(top) / total * 100,
                2,
            )

        return {
            "top_3_clients_share": (
                share(clients, 3)
            ),
            "top_3_suppliers_share": (
                share(suppliers, 3)
            ),
            "total_revenue": total,
            "total_commission": (
                self.ledger
                .total_commission()
            ),
        }

    def suppliers_by_revenue(
        self,
        limit: int = 10,
    ) -> List[Dict[str, Any]]:

        return self.ledger.top_suppliers(
            limit
        )
