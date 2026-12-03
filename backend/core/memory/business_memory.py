from datetime import datetime
from typing import Any
from typing import Dict
from typing import List

from backend.core.memory.sales_transaction import (
    SalesTransaction,
)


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

        self.sales: List[
            SalesTransaction
        ] = []

        self.total_revenue: float = 0.0
        self.total_commission: float = 0.0

        self.created_at = datetime.now()

    def _exists(
        self,
        collection,
        field,
        value,
    ):

        for item in collection:

            if item.get(field) == value:
                return True

        return False

    def add_client(
        self,
        client: Dict[str, Any],
    ) -> None:

        name = str(
            client.get("name", "") or ""
        ).strip()

        if not name or name.lower() == "nan":
            return

        if self._exists(
            self.clients,
            "name",
            name,
        ):
            return

        self.clients.append(client)

    def add_supplier(
        self,
        supplier: Dict[str, Any],
    ) -> None:

        name = str(
            supplier.get("name", "") or ""
        ).strip()

        if not name or name.lower() == "nan":
            return

        if self._exists(
            self.suppliers,
            "name",
            name,
        ):
            return

        self.suppliers.append(supplier)

    def add_product(
        self,
        product: Dict[str, Any],
    ) -> None:

        name = str(
            product.get("name", "") or ""
        ).strip()

        supplier = str(
            product.get("supplier", "") or ""
        ).strip()

        if not name or name.lower() == "nan":
            return

        for existing in self.products:

            if (
                existing.get("name", "") == name
                and existing.get("supplier", "") == supplier
            ):
                return

        self.products.append(product)

    def add_sale(
        self,
        transaction: SalesTransaction,
    ) -> bool:

        if transaction is None:
            return False

        if not transaction.client:
            return False

        if (
            transaction.revenue == 0
            and transaction.commission == 0
        ):
            return False

        self.sales.append(transaction)

        return True

    def add_sales(
        self,
        transactions,
    ) -> int:

        added = 0

        for transaction in transactions or []:

            if self.add_sale(transaction):
                added += 1

        return added

    def add_visit(
        self,
        visit: Dict[str, Any],
    ) -> None:

        self.visits.append(visit)

    def add_opportunity(
        self,
        opportunity: Dict[str, Any],
    ) -> None:

        self.opportunities.append(opportunity)

    def add_contract(
        self,
        contract: Dict[str, Any],
    ) -> None:

        name = (
            contract.get("name")
            or contract.get("value")
            or ""
        )

        if name and self._exists(
            self.contracts,
            "name",
            name,
        ):
            return

        self.contracts.append(contract)

    def add_order(
        self,
        order: Dict[str, Any],
    ) -> None:

        value = (
            order.get("name")
            or order.get("value")
            or ""
        )

        if value and self._exists(
            self.orders,
            "value",
            value,
        ):
            return

        self.orders.append(order)

    def add_invoice(
        self,
        invoice: Dict[str, Any],
    ) -> None:

        value = (
            invoice.get("name")
            or invoice.get("value")
            or ""
        )

        if value and self._exists(
            self.invoices,
            "value",
            value,
        ):
            return

        self.invoices.append(invoice)

    def add_territory(
        self,
        territory: Dict[str, Any],
    ) -> None:

        name = territory.get("name") or ""

        if name and self._exists(
            self.territories,
            "name",
            name,
        ):
            return

        self.territories.append(territory)

    def add_objective(
        self,
        objective: Dict[str, Any],
    ) -> None:

        self.objectives.append(objective)

    def update_totals(
        self,
        revenue: float = 0.0,
        commission: float = 0.0,
    ) -> None:

        self.total_revenue += revenue
        self.total_commission += commission

    def recompute_totals(self) -> None:

        self.total_revenue = round(
            sum(
                sale.revenue
                for sale in self.sales
            ),
            2,
        )

        self.total_commission = round(
            sum(
                sale.commission
                for sale in self.sales
            ),
            2,
        )

    def revenue_by_client(
        self,
    ) -> Dict[str, float]:

        result = {}

        for sale in self.sales:

            if not sale.client:
                continue

            result[sale.client] = (
                result.get(sale.client, 0)
                + sale.revenue
            )

        return {
            key: round(value, 2)
            for key, value in result.items()
        }

    def revenue_by_supplier(
        self,
    ) -> Dict[str, float]:

        result = {}

        for sale in self.sales:

            if not sale.supplier:
                continue

            result[sale.supplier] = (
                result.get(sale.supplier, 0)
                + sale.revenue
            )

        return {
            key: round(value, 2)
            for key, value in result.items()
        }

    def _rank(
        self,
        values: Dict[str, float],
        label: str,
        limit: int,
    ):

        total = self.total_revenue

        ranking = sorted(
            values.items(),
            key=lambda x: x[1],
            reverse=True,
        )

        rows = []

        for key, value in ranking[:limit]:

            rows.append(
                {
                    label: key,
                    "revenue": value,
                    "share": (
                        round(value / total * 100, 2)
                        if total > 0
                        else 0.0
                    ),
                }
            )

        return rows

    def top_clients(
        self,
        limit: int = 10,
    ):

        return self._rank(
            self.revenue_by_client(),
            "client",
            limit,
        )

    def top_suppliers(
        self,
        limit: int = 10,
    ):

        return self._rank(
            self.revenue_by_supplier(),
            "supplier",
            limit,
        )

    def revenue_by_period(
        self,
    ) -> Dict[str, float]:

        result = {}

        for sale in self.sales:

            if not sale.period:
                continue

            result[sale.period] = (
                result.get(sale.period, 0)
                + sale.revenue
            )

        return {
            key: round(value, 2)
            for key, value in result.items()
        }

    def get_summary(self):

        return {
            "clients": len(self.clients),
            "suppliers": len(self.suppliers),
            "products": len(self.products),
            "visits": len(self.visits),
            "opportunities": len(
                self.opportunities
            ),
            "contracts": len(self.contracts),
            "orders": len(self.orders),
            "invoices": len(self.invoices),
            "territories": len(
                self.territories
            ),
            "objectives": len(self.objectives),
            "sales": len(self.sales),
            "total_revenue": self.total_revenue,
            "total_commission": (
                self.total_commission
            ),
            "created_at": (
                self.created_at.isoformat()
            ),
        }
