from collections import defaultdict
from typing import Any
from typing import Dict
from typing import List

from backend.core.memory.sales_transaction import (
    SalesTransaction,
)


class SalesLedger:

    def __init__(self):

        self.transactions: List[
            SalesTransaction
        ] = []

    def add(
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

        for existing in self.transactions:

            if (
                existing.client == transaction.client
                and existing.supplier == transaction.supplier
                and existing.period == transaction.period
                and existing.order_date == transaction.order_date
                and existing.revenue == transaction.revenue
                and existing.commission == transaction.commission
                and existing.source_document == transaction.source_document
            ):
                return False

        self.transactions.append(transaction)

        return True

    def add_many(
        self,
        transactions,
    ) -> int:

        added = 0

        for transaction in transactions or []:

            if self.add(transaction):
                added += 1

        return added

    def total_revenue(self) -> float:

        return round(
            sum(
                transaction.revenue
                for transaction in self.transactions
            ),
            2,
        )

    def total_commission(self) -> float:

        return round(
            sum(
                transaction.commission
                for transaction in self.transactions
            ),
            2,
        )

    def _group(
        self,
        key,
        value=lambda t: t.revenue,
        require=None,
    ) -> Dict[str, float]:

        result = defaultdict(float)

        for transaction in self.transactions:

            name = key(transaction)

            if not name:
                continue

            if require and not require(transaction):
                continue

            result[name] += value(transaction)

        return {
            key: round(amount, 2)
            for key, amount in result.items()
        }

    def revenue_by_client(
        self,
    ) -> Dict[str, float]:

        return self._group(
            lambda t: t.client
        )

    def commission_by_client(
        self,
    ) -> Dict[str, float]:

        return self._group(
            lambda t: t.client,
            value=lambda t: t.commission,
        )

    def revenue_by_supplier(
        self,
    ) -> Dict[str, float]:

        return self._group(
            lambda t: t.supplier
        )

    def commission_by_supplier(
        self,
    ) -> Dict[str, float]:

        return self._group(
            lambda t: t.supplier,
            value=lambda t: t.commission,
        )

    def revenue_by_period(
        self,
    ) -> Dict[str, float]:

        return self._group(
            lambda t: t.period
        )

    def clients_of_supplier(
        self,
    ) -> Dict[str, set]:

        result = defaultdict(set)

        for transaction in self.transactions:

            if not transaction.supplier:
                continue

            result[
                transaction.supplier
            ].add(transaction.client)

        return dict(result)

    def suppliers_of_client(
        self,
    ) -> Dict[str, set]:

        result = defaultdict(set)

        for transaction in self.transactions:

            if not transaction.client:
                continue

            if not transaction.supplier:
                continue

            result[
                transaction.client
            ].add(transaction.supplier)

        return dict(result)

    def _rank(
        self,
        values: Dict[str, float],
        label: str,
        limit: int,
        total: float,
    ) -> List[Dict[str, Any]]:

        ranking = sorted(
            values.items(),
            key=lambda item: item[1],
            reverse=True,
        )

        rows = []

        for key, value in ranking[:limit]:

            rows.append(
                {
                    label: key,
                    "revenue": value,
                    "share": (
                        round(
                            value / total * 100,
                            2,
                        )
                        if total > 0
                        else 0.0
                    ),
                }
            )

        return rows

    def top_clients(
        self,
        limit: int = 10,
    ) -> List[Dict[str, Any]]:

        return self._rank(
            self.revenue_by_client(),
            "client",
            limit,
            self.total_revenue(),
        )

    def top_suppliers(
        self,
        limit: int = 10,
    ) -> List[Dict[str, Any]]:

        return self._rank(
            self.revenue_by_supplier(),
            "supplier",
            limit,
            self.total_revenue(),
        )

    def supplier_dependency(
        self,
    ) -> List[Dict[str, Any]]:

        total = self.total_revenue()

        commission = (
            self.commission_by_supplier()
        )

        clients = self.clients_of_supplier()

        dependency = []

        for row in self._rank(
            self.revenue_by_supplier(),
            "supplier",
            1000,
            total,
        ):

            share = row["share"]

            if share >= 40:
                level = "critique"

            elif share >= 25:
                level = "eleve"

            elif share >= 15:
                level = "modere"

            else:
                level = "faible"

            dependency.append(
                {
                    "supplier": (
                        row["supplier"]
                    ),
                    "revenue": row[
                        "revenue"
                    ],
                    "commission": (
                        commission.get(
                            row["supplier"],
                            0.0,
                        )
                    ),
                    "share": share,
                    "level": level,
                    "client_count": len(
                        clients.get(
                            row["supplier"],
                            set(),
                        )
                    ),
                }
            )

        return dependency

    def concentration_client(
        self,
    ) -> List[Dict[str, Any]]:

        return self._rank(
            self.revenue_by_client(),
            "client",
            5,
            self.total_revenue(),
        )

    def summary(self) -> Dict[str, Any]:

        return {
            "transactions": len(self.transactions),
            "total_revenue": (
                self.total_revenue()
            ),
            "total_commission": (
                self.total_commission()
            ),
            "average_rate": (
                round(
                    self.total_commission()
                    / self.total_revenue()
                    * 100,
                    2,
                )
                if self.total_revenue() > 0
                else 0.0
            ),
            "clients": len(
                self.revenue_by_client()
            ),
            "suppliers": len(
                self.revenue_by_supplier()
            ),
            "periods": len(
                self.revenue_by_period()
            ),
        }
