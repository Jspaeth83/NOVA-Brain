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

    def revenue_by_client(
        self,
    ) -> Dict[str, float]:

        result = defaultdict(float)

        for transaction in self.transactions:

            result[transaction.client] += transaction.revenue

        return {
            key: round(value, 2)
            for key, value in result.items()
        }

    def commission_by_client(
        self,
    ) -> Dict[str, float]:

        result = defaultdict(float)

        for transaction in self.transactions:

            result[transaction.client] += transaction.commission

        return {
            key: round(value, 2)
            for key, value in result.items()
        }

    def revenue_by_supplier(
        self,
    ) -> Dict[str, float]:

        result = defaultdict(float)

        for transaction in self.transactions:

            if not transaction.supplier:
                continue

            result[transaction.supplier] += transaction.revenue

        return {
            key: round(value, 2)
            for key, value in result.items()
        }

    def commission_by_supplier(
        self,
    ) -> Dict[str, float]:

        result = defaultdict(float)

        for transaction in self.transactions:

            if not transaction.supplier:
                continue

            result[transaction.supplier] += transaction.commission

        return {
            key: round(value, 2)
            for key, value in result.items()
        }

    def revenue_by_period(
        self,
    ) -> Dict[str, float]:

        result = defaultdict(float)

        for transaction in self.transactions:

            if not transaction.period:
                continue

            result[transaction.period] += transaction.revenue

        return {
            key: round(value, 2)
            for key, value in result.items()
        }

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

            row = {
                label: key,
                "revenue": value,
                "share": (
                    round(value / total * 100, 2)
                    if total > 0
                    else 0.0
                ),
            }

            rows.append(row)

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
                    "supplier": row["supplier"],
                    "revenue": row["revenue"],
                    "share": share,
                    "level": level,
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

    def critical_suppliers(
        self,
        threshold: float = 40.0,
    ) -> List[Dict[str, Any]]:

        return [
            item
            for item in self.supplier_dependency()
            if item["share"] >= threshold
        ]

    def summary(self) -> Dict[str, Any]:

        return {
            "transactions": len(self.transactions),
            "total_revenue": self.total_revenue(),
            "total_commission": self.total_commission(),
            "clients": len(self.revenue_by_client()),
            "suppliers": len(self.revenue_by_supplier()),
            "periods": len(self.revenue_by_period()),
        }
