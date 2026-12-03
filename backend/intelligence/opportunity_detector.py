from collections import defaultdict
from typing import Any
from typing import Dict
from typing import List

from backend.core.memory.sales_transaction import (
    SalesTransaction,
)


class OpportunityDetector:

    def detect(
        self,
        sales: List[SalesTransaction],
    ) -> Dict[str, Any]:

        active = [
            sale
            for sale in (sales or [])
            if sale.client
        ]

        if not active:
            return self._empty()

        total_revenue = sum(
            sale.revenue
            for sale in active
        )

        total_commission = sum(
            sale.commission
            for sale in active
        )

        revenue_by_supplier = (
            defaultdict(float)
        )

        commission_by_supplier = (
            defaultdict(float)
        )

        revenue_by_client = defaultdict(float)

        clients_by_supplier = (
            defaultdict(set)
        )

        suppliers_by_client = (
            defaultdict(set)
        )

        for sale in active:

            revenue_by_client[
                sale.client
            ] += sale.revenue

            if not sale.supplier:
                continue

            revenue_by_supplier[
                sale.supplier
            ] += sale.revenue

            commission_by_supplier[
                sale.supplier
            ] += sale.commission

            clients_by_supplier[
                sale.supplier
            ].add(sale.client)

            suppliers_by_client[
                sale.client
            ].add(sale.supplier)

        opportunities: List[
            Dict[str, Any]
        ] = []

        risks: List[Dict[str, Any]] = []

        if total_revenue > 0:

            opportunities.extend(
                self._client_potential(
                    revenue_by_client,
                    total_revenue,
                )
            )

            opportunities.extend(
                self._single_client_suppliers(
                    clients_by_supplier,
                    revenue_by_supplier,
                )
            )

            opportunities.extend(
                self._mono_supplier_clients(
                    suppliers_by_client,
                    revenue_by_client,
                )
            )

            risks.extend(
                self._supplier_dependency(
                    revenue_by_supplier,
                    total_revenue,
                )
            )

            risks.extend(
                self._client_concentration(
                    revenue_by_client,
                    total_revenue,
                )
            )

        return {
            "opportunities": opportunities,
            "risks": risks,
            "revenue": round(
                total_revenue,
                2,
            ),
            "commission": round(
                total_commission,
                2,
            ),
            "commission_rate": (
                round(
                    total_commission
                    / total_revenue
                    * 100,
                    2,
                )
                if total_revenue > 0
                else 0.0
            ),
            "supplier_dependency": (
                self._dependency_table(
                    revenue_by_supplier,
                    commission_by_supplier,
                    total_revenue,
                )
            ),
        }

    def _client_potential(
        self,
        revenue_by_client: Dict[str, float],
        total_revenue: float,
    ) -> List[Dict[str, Any]]:

        ranking = sorted(
            revenue_by_client.items(),
            key=lambda item: item[1],
            reverse=True,
        )[:5]

        opportunities = []

        for client, revenue in ranking:

            share = (
                revenue / total_revenue * 100
            )

            opportunities.append(
                {
                    "type": "client_potential",
                    "priority": 1,
                    "title": (
                        f"Developper {client}"
                    ),
                    "detail": (
                        f"{revenue:,.2f} \u20ac de CA "
                        f"({share:.1f} % du total). "
                        "Client sur lequel "
                        "concentrer l'effort "
                        "commercial."
                    ),
                    "client": client,
                    "supplier": "",
                    "revenue": round(revenue, 2),
                    "impact": round(
                        revenue * 0.15,
                        2,
                    ),
                }
            )

        return opportunities

    def _single_client_suppliers(
        self,
        clients_by_supplier: Dict[str, set],
        revenue_by_supplier: Dict[str, float],
    ) -> List[Dict[str, Any]]:

        opportunities = []

        ranking = sorted(
            revenue_by_supplier.items(),
            key=lambda item: item[1],
            reverse=True,
        )

        for supplier, revenue in ranking[:10]:

            clients = (
                clients_by_supplier.get(
                    supplier,
                    set(),
                )
            )

            if len(clients) != 1:
                continue

            client = sorted(clients)[0]

            opportunities.append(
                {
                    "type": (
                        "supplier_single_client"
                    ),
                    "priority": 2,
                    "title": (
                        f"Elargir {supplier}"
                    ),
                    "detail": (
                        "Tout le CA de ce "
                        "fournisseur passe par "
                        f"un seul client : "
                        f"{client} "
                        f"({revenue:,.2f} \u20ac)."
                    ),
                    "client": client,
                    "supplier": supplier,
                    "revenue": round(revenue, 2),
                    "impact": round(
                        revenue * 0.10,
                        2,
                    ),
                }
            )

        return opportunities

    def _mono_supplier_clients(
        self,
        suppliers_by_client: Dict[str, set],
        revenue_by_client: Dict[str, float],
    ) -> List[Dict[str, Any]]:

        opportunities = []

        ranking = sorted(
            revenue_by_client.items(),
            key=lambda item: item[1],
            reverse=True,
        )

        for client, revenue in ranking:

            suppliers = (
                suppliers_by_client.get(
                    client,
                    set(),
                )
            )

            if len(suppliers) != 1:
                continue

            supplier = sorted(suppliers)[0]

            opportunities.append(
                {
                    "type": (
                        "client_mono_supplier"
                    ),
                    "priority": 2,
                    "title": (
                        f"Diversifier {client}"
                    ),
                    "detail": (
                        "Ce client n'achete "
                        "qu'aupres d'un seul "
                        f"fournisseur : "
                        f"{supplier} "
                        f"({revenue:,.2f} \u20ac)."
                    ),
                    "client": client,
                    "supplier": supplier,
                    "revenue": round(revenue, 2),
                    "impact": round(
                        revenue * 0.10,
                        2,
                    ),
                }
            )

        return opportunities[:10]

    def _supplier_dependency(
        self,
        revenue_by_supplier: Dict[str, float],
        total_revenue: float,
    ) -> List[Dict[str, Any]]:

        risks = []

        for supplier, revenue in (
            revenue_by_supplier.items()
        ):

            share = (
                revenue / total_revenue * 100
            )

            if share < 25:
                continue

            level = (
                "critique"
                if share >= 40
                else "eleve"
            )

            risks.append(
                {
                    "type": (
                        "supplier_dependency"
                    ),
                    "severity": level,
                    "title": (
                        "Dependance fournisseur : "
                        f"{supplier}"
                    ),
                    "detail": (
                        f"{share:.1f} % du CA "
                        f"({revenue:,.2f} \u20ac) "
                        "repose sur ce "
                        "fournisseur."
                    ),
                    "supplier": supplier,
                    "revenue": round(revenue, 2),
                    "share": round(share, 2),
                }
            )

        risks.sort(
            key=lambda item: item["share"],
            reverse=True,
        )

        return risks

    def _client_concentration(
        self,
        revenue_by_client: Dict[str, float],
        total_revenue: float,
    ) -> List[Dict[str, Any]]:

        risks = []

        for client, revenue in (
            revenue_by_client.items()
        ):

            share = (
                revenue / total_revenue * 100
            )

            if share < 10:
                continue

            risks.append(
                {
                    "type": (
                        "client_concentration"
                    ),
                    "severity": (
                        "critique"
                        if share >= 20
                        else "eleve"
                    ),
                    "title": (
                        "Concentration client : "
                        f"{client}"
                    ),
                    "detail": (
                        f"{share:.1f} % du CA "
                        f"({revenue:,.2f} \u20ac) "
                        "depend de ce client."
                    ),
                    "client": client,
                    "revenue": round(revenue, 2),
                    "share": round(share, 2),
                }
            )

        risks.sort(
            key=lambda item: item["share"],
            reverse=True,
        )

        return risks

    def _dependency_table(
        self,
        revenue_by_supplier: Dict[str, float],
        commission_by_supplier: Dict[str, float],
        total_revenue: float,
    ) -> List[Dict[str, Any]]:

        ranking = sorted(
            revenue_by_supplier.items(),
            key=lambda item: item[1],
            reverse=True,
        )

        table = []

        for supplier, revenue in ranking:

            table.append(
                {
                    "supplier": supplier,
                    "revenue": round(revenue, 2),
                    "commission": round(
                        commission_by_supplier
                        .get(supplier, 0.0),
                        2,
                    ),
                    "share": (
                        round(
                            revenue
                            / total_revenue
                            * 100,
                            2,
                        )
                        if total_revenue > 0
                        else 0.0
                    ),
                }
            )

        return table

    def _empty(self) -> Dict[str, Any]:

        return {
            "opportunities": [],
            "risks": [],
            "revenue": 0.0,
            "commission": 0.0,
            "commission_rate": 0.0,
            "supplier_dependency": [],
        }
