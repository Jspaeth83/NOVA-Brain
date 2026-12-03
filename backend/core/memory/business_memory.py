from datetime import datetime
from typing import Any
from typing import Dict
from typing import List


class BusinessMemory:

    def __init__(self):

        self.clients: List[Dict[str, Any]] = []
        self.suppliers: List[Dict[str, Any]] = []
        self.products: List[Dict[str, Any]] = []

        self.visits: List[Dict[str, Any]] = []
        self.opportunities: List[Dict[str, Any]] = []

        self.contracts: List[Dict[str, Any]] = []
        self.orders: List[Dict[str, Any]] = []
        self.invoices: List[Dict[str, Any]] = []

        self.territories: List[Dict[str, Any]] = []
        self.objectives: List[Dict[str, Any]] = []

        self.total_revenue: float = 0.0
        self.total_commission: float = 0.0

        self.created_at = datetime.now()

    #
    # --------------------------------------------------
    # Déduplication
    # --------------------------------------------------
    #

    def _exists(
        self,
        collection,
        field,
        value,
    ):

        for item in collection:

            if (
                item.get(field)
                == value
            ):
                return True

        return False

    #
    # --------------------------------------------------
    # Référentiels
    # --------------------------------------------------
    #

    def add_client(
        self,
        client: Dict[str, Any],
    ) -> None:

        name = (
            client.get("name", "")
            .strip()
        )

        if not name:
            return

        if self._exists(
            self.clients,
            "name",
            name,
        ):
            return

        self.clients.append(
            client
        )

    def add_supplier(
        self,
        supplier: Dict[str, Any],
    ) -> None:

        name = (
            supplier.get("name", "")
            .strip()
        )

        if not name:
            return

        if self._exists(
            self.suppliers,
            "name",
            name,
        ):
            return

        self.suppliers.append(
            supplier
        )

    def add_product(
        self,
        product: Dict[str, Any],
    ) -> None:

        name = (
            product.get("name", "")
            .strip()
        )

        supplier = (
            product.get(
                "supplier",
                "",
            )
            .strip()
        )

        if not name:
            return

        for existing in (
            self.products
        ):

            if (
                existing.get(
                    "name",
                    "",
                )
                == name
                and existing.get(
                    "supplier",
                    "",
                )
                == supplier
            ):
                return

        self.products.append(
            product
        )

    #
    # --------------------------------------------------
    # Activité
    # --------------------------------------------------
    #

    def add_visit(
        self,
        visit: Dict[str, Any],
    ) -> None:

        self.visits.append(
            visit
        )

    def add_opportunity(
        self,
        opportunity: Dict[str, Any],
    ) -> None:

        self.opportunities.append(
            opportunity
        )

    def add_contract(
        self,
        contract: Dict[str, Any],
    ) -> None:

        name = (
            contract.get("name")
            or contract.get(
                "value"
            )
            or ""
        )

        if (
            name
            and self._exists(
                self.contracts,
                "name",
                name,
            )
        ):
            return

        self.contracts.append(
            contract
        )

    def add_order(
        self,
        order: Dict[str, Any],
    ) -> None:

        value = (
            order.get("name")
            or order.get(
                "value"
            )
            or ""
        )

        if (
            value
            and self._exists(
                self.orders,
                "value",
                value,
            )
        ):
            return

        self.orders.append(
            order
        )

    def add_invoice(
        self,
        invoice: Dict[str, Any],
    ) -> None:

        value = (
            invoice.get("name")
            or invoice.get(
                "value"
            )
            or ""
        )

        if (
            value
            and self._exists(
                self.invoices,
                "value",
                value,
            )
        ):
            return

        self.invoices.append(
            invoice
        )

    def add_territory(
        self,
        territory: Dict[str, Any],
    ) -> None:

        name = (
            territory.get("name")
            or ""
        )

        if (
            name
            and self._exists(
                self.territories,
                "name",
                name,
            )
        ):
            return

        self.territories.append(
            territory
        )

    def add_objective(
        self,
        objective: Dict[str, Any],
    ) -> None:

        self.objectives.append(
            objective
        )

    #
    # --------------------------------------------------
    # Consolidation financière
    # --------------------------------------------------
    #

    def update_totals(
        self,
        revenue: float = 0.0,
        commission: float = 0.0,
    ) -> None:

        self.total_revenue += revenue
        self.total_commission += commission

    #
    # --------------------------------------------------
    # Analyse
    # --------------------------------------------------
    #

    def revenue_by_client(
        self,
    ) -> Dict[str, float]:

        result = {}

        for opportunity in (
            self.opportunities
        ):

            client = (
                opportunity.get(
                    "client"
                )
            )

            if not client:
                continue

            revenue = float(
                opportunity.get(
                    "revenue",
                    0,
                )
            )

            result[client] = (
                result.get(
                    client,
                    0,
                )
                + revenue
            )

        return result

    def revenue_by_supplier(
        self,
    ) -> Dict[str, float]:

        result = {}

        for opportunity in (
            self.opportunities
        ):

            supplier = (
                opportunity.get(
                    "supplier"
                )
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
                result.get(
                    supplier,
                    0,
                )
                + revenue
            )

        return result

    def top_clients(
        self,
        limit: int = 10,
    ):

        revenues = (
            self.revenue_by_client()
        )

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
            for client, revenue in ranking[
                :limit
            ]
        ]

    def top_suppliers(
        self,
        limit: int = 10,
    ):

        revenues = (
            self.revenue_by_supplier()
        )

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
            for supplier, revenue in ranking[
                :limit
            ]
        ]

    #
    # --------------------------------------------------
    # Synthèse
    # --------------------------------------------------
    #

    def get_summary(
        self,
    ):

        return {
            "clients": len(
                self.clients
            ),
            "suppliers": len(
                self.suppliers
            ),
            "products": len(
                self.products
            ),
            "visits": len(
                self.visits
            ),
            "opportunities": len(
                self.opportunities
            ),
            "contracts": len(
                self.contracts
            ),
            "orders": len(
                self.orders
            ),
            "invoices": len(
                self.invoices
            ),
            "territories": len(
                self.territories
            ),
            "objectives": len(
                self.objectives
            ),
            "total_revenue": self.total_revenue,
            "total_commission": self.total_commission,
            "created_at": self.created_at.isoformat(),
        }