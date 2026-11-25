from datetime import datetime
from typing import Any, Dict, List


class BusinessMemory:
    """
    Mémoire métier centrale de NOVA Brain.

    Cette mémoire constitue la source unique de vérité
    utilisée par les moteurs d'analyse, de décision,
    de prévision et de recommandation.
    """

    def __init__(self):

        # Référentiels
        self.clients: List[Dict[str, Any]] = []
        self.suppliers: List[Dict[str, Any]] = []
        self.products: List[Dict[str, Any]] = []

        # Activité commerciale
        self.visits: List[Dict[str, Any]] = []
        self.opportunities: List[Dict[str, Any]] = []

        # Données métier
        self.contracts: List[Dict[str, Any]] = []
        self.orders: List[Dict[str, Any]] = []
        self.invoices: List[Dict[str, Any]] = []
        self.territories: List[Dict[str, Any]] = []
        self.objectives: List[Dict[str, Any]] = []

        # KPI consolidés
        self.total_revenue: float = 0.0
        self.total_commission: float = 0.0

        self.created_at = datetime.now()

    # --------------------------------------------------
    # Référentiels
    # --------------------------------------------------

    def add_client(self, client: Dict[str, Any]) -> None:
        self.clients.append(client)

    def add_supplier(self, supplier: Dict[str, Any]) -> None:
        self.suppliers.append(supplier)

    def add_product(self, product: Dict[str, Any]) -> None:
        self.products.append(product)

    # --------------------------------------------------
    # Activité
    # --------------------------------------------------

    def add_visit(self, visit: Dict[str, Any]) -> None:
        self.visits.append(visit)

    def add_opportunity(self, opportunity: Dict[str, Any]) -> None:
        self.opportunities.append(opportunity)

    def add_contract(self, contract: Dict[str, Any]) -> None:
        self.contracts.append(contract)

    def add_order(self, order: Dict[str, Any]) -> None:
        self.orders.append(order)

    def add_invoice(self, invoice: Dict[str, Any]) -> None:
        self.invoices.append(invoice)

    def add_territory(self, territory: Dict[str, Any]) -> None:
        self.territories.append(territory)

    def add_objective(self, objective: Dict[str, Any]) -> None:
        self.objectives.append(objective)

    # --------------------------------------------------
    # Consolidation financière
    # --------------------------------------------------

    def update_totals(
        self,
        revenue: float = 0.0,
        commission: float = 0.0,
    ) -> None:

        self.total_revenue += revenue
        self.total_commission += commission

    def revenue_by_client(self) -> Dict[str, float]:

        result: Dict[str, float] = {}

        for opportunity in self.opportunities:

            client = opportunity.get("client")

            if not client:
                continue

            revenue = float(
                opportunity.get(
                    "revenue",
                    0,
                )
            )

            result[client] = (
                result.get(client, 0)
                + revenue
            )

        return result

    def revenue_by_supplier(self) -> Dict[str, float]:

        result: Dict[str, float] = {}

        for opportunity in self.opportunities:

            supplier = opportunity.get(
                "supplier"
            )

            if not supplier:
                continue

            revenue = float(
                opportunity.get(
                    "revenue",
                    0,
                )
            )

            result[supplier] = (
                result.get(supplier, 0)
                + revenue
            )

        return result

    def top_clients(
        self,
        limit: int = 10,
    ) -> List[Dict[str, Any]]:

        revenues = self.revenue_by_client()

        ranking = sorted(
            revenues.items(),
            key=lambda x: x[1],
            reverse=True,
        )

        return [
            {
                "client": client,
                "revenue": revenue,
            }
            for client, revenue in ranking[:limit]
        ]

    def top_suppliers(
        self,
        limit: int = 10,
    ) -> List[Dict[str, Any]]:

        revenues = self.revenue_by_supplier()

        ranking = sorted(
            revenues.items(),
            key=lambda x: x[1],
            reverse=True,
        )

        return [
            {
                "supplier": supplier,
                "revenue": revenue,
            }
            for supplier, revenue in ranking[:limit]
        ]

    # --------------------------------------------------
    # Synthèse
    # --------------------------------------------------

    def get_summary(self) -> Dict[str, Any]:

        return {
            "clients": len(self.clients),
            "suppliers": len(self.suppliers),
            "products": len(self.products),
            "visits": len(self.visits),
            "opportunities": len(self.opportunities),
            "contracts": len(self.contracts),
            "orders": len(self.orders),
            "invoices": len(self.invoices),
            "territories": len(self.territories),
            "objectives": len(self.objectives),
            "total_revenue": self.total_revenue,
            "total_commission": self.total_commission,
            "created_at": self.created_at.isoformat(),
        }


if __name__ == "__main__":

    memory = BusinessMemory()

    memory.add_client(
        {
            "name": "Client Test",
            "city": "Mulhouse",
        }
    )

    memory.add_supplier(
        {
            "name": "Supplier Test",
        }
    )

    memory.add_opportunity(
        {
            "client": "Client Test",
            "supplier": "Supplier Test",
            "revenue": 5000,
        }
    )

    memory.update_totals(
        revenue=5000,
        commission=750,
    )

    print()
    print("===== NOVA BUSINESS MEMORY =====")
    print(memory.get_summary())
    print()