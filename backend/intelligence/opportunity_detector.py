"""
Detection d'opportunites et de risques commerciaux reels.

Toutes les detections s'appuient exclusivement sur les ventes
issues des documents importes.

Regles temporelles (croissance fournisseur, client inactif) :
elles ne sont produites QUE si les documents portent des dates.

Reference temporelle : le dernier mois present dans les documents,
jamais la date systeme.
"""

from collections import defaultdict
from typing import Any
from typing import Dict
from typing import List


class OpportunityDetector:

    DEPENDENCY_THRESHOLD = 25.0

    CRITICAL_THRESHOLD = 40.0

    CONCENTRATION_THRESHOLD = 10.0

    INACTIVE_MONTHS = 3

    GROWTH_THRESHOLD = 20.0

    def detect(
        self,
        sales,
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
                    commission_by_supplier,
                    clients_by_supplier,
                    total_revenue,
                )
            )

            risks.extend(
                self._client_concentration(
                    revenue_by_client,
                    total_revenue,
                )
            )

        timeline = self._timeline_analysis(
            active
        )

        if timeline:

            opportunities.extend(
                timeline["growth"]
            )

            risks.extend(
                timeline["inactive"],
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
                    clients_by_supplier,
                    total_revenue,
                )
            ),
            "has_dates": bool(
                timeline
            ),
            "reference_period": (
                timeline["reference"]
                if timeline
                else ""
            ),
        }

    #
    # --------------------------------------------------
    # Analyse temporelle
    #

    def _timeline_analysis(
        self,
        sales,
    ) -> Dict[str, Any] | None:

        periods = [
            sale.period
            for sale in sales
            if sale.period
        ]

        if not periods:
            return None

        try:

            keys = sorted(
                {
                    (
                        int(sale.period[0:4]),
                        int(sale.period[5:7]),
                    )
                    for sale in sales
                    if sale.period
                    and len(sale.period) >= 7
                }
            )

        except ValueError:

            return None

        if len(keys) < 2:
            return None

        reference = keys[-1]

        def month_index(
            key,
        ) -> int:

            return key[0] * 12 + key[1]

        reference_index = month_index(
            reference
        )

        by_supplier: Dict[
            str,
            Dict[tuple, float],
        ] = defaultdict(
            lambda: defaultdict(float)
        )

        by_client: Dict[
            str,
            Dict[tuple, float],
        ] = defaultdict(
            lambda: defaultdict(float)
        )

        for sale in sales:

            if (
                not sale.period
                or len(sale.period) < 7
            ):
                continue

            try:

                key = (
                    int(sale.period[0:4]),
                    int(sale.period[5:7]),
                )

            except ValueError:

                continue

            if sale.supplier:

                by_supplier[
                    sale.supplier
                ][key] += sale.revenue

            by_client[
                sale.client
            ][key] += sale.revenue

        growth: List[
            Dict[str, Any]
        ] = []

        for supplier, months in (
            by_supplier.items()
        ):

            growth.extend(
                self._supplier_growth(
                    supplier,
                    months,
                    reference,
                    reference_index,
                    month_index,
                )
            )

        inactive: List[
            Dict[str, Any]
        ] = []

        for client, months in (
            by_client.items()
        ):

            last = max(months)

            gap = (
                reference_index
                - month_index(last)
            )

            if gap < self.INACTIVE_MONTHS:
                continue

            annual = sum(months.values())

            inactive.append(
                {
                    "type": "inactive_client",
                    "severity": (
                        "critique"
                        if gap >= 6
                        else "eleve"
                    ),
                    "title": (
                        "Client inactif : "
                        f"{client}"
                    ),
                    "detail": (
                        f"Aucune commande "
                        f"depuis {gap} mois. "
                        f"CA annuel : "
                        f"{annual:,.2f} \u20ac."
                    ),
                    "client": client,
                    "revenue": round(
                        annual,
                        2,
                    ),
                    "share": round(
                        annual
                        / max(
                            1.0,
                            sum(
                                sum(
                                    value.values()
                                )
                                for value in (
                                    by_client.values()
                                )
                            ),
                        )
                        * 100,
                        2,
                    ),
                    "months_inactive": gap,
                }
            )

        inactive.sort(
            key=lambda item: (
                item["months_inactive"],
                item["revenue"],
            ),
            reverse=True,
        )

        return {
            "reference": (
                f"{reference[0]}-{reference[1]:02d}"
            ),
            "growth": growth,
            "inactive": inactive[:10],
        }

    def _supplier_growth(
        self,
        supplier: str,
        months: Dict[tuple, float],
        reference: tuple,
        reference_index: int,
        month_index,
    ) -> List[Dict[str, Any]]:

        current = months.get(
            reference,
            0.0,
        )

        if current <= 0:
            return []

        previous_total = 0.0

        for key, value in months.items():

            gap = (
                reference_index
                - month_index(key)
            )

            if 1 <= gap <= 3:
                previous_total += value

        if previous_total <= 0:
            return []

        previous_average = (
            previous_total / 3
        )

        variation = (
            (current - previous_average)
            / previous_average
            * 100
        )

        if variation < self.GROWTH_THRESHOLD:
            return []

        return [
            {
                "type": "supplier_growth",
                "priority": 1,
                "title": (
                    f"Croissance : {supplier}"
                ),
                "detail": (
                    f"+{variation:.0f} % sur le "
                    "dernier mois par rapport "
                    "a la moyenne des trois "
                    "precedents "
                    f"({current:,.2f} \u20ac "
                    "contre "
                    f"{previous_average:,.2f} \u20ac)."
                ),
                "client": "",
                "supplier": supplier,
                "revenue": round(
                    current,
                    2,
                ),
                "impact": round(
                    current
                    - previous_average,
                    2,
                ),
                "growth": round(
                    variation,
                    2,
                ),
            }
        ]

    #
    # --------------------------------------------------
    # Opportunites
    #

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
                        f"un seul client : {client} "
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
                        f"fournisseur : {supplier} "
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

    #
    # --------------------------------------------------
    # Risques
    #

    def _supplier_dependency(
        self,
        revenue_by_supplier: Dict[str, float],
        commission_by_supplier: Dict[str, float],
        clients_by_supplier: Dict[str, set],
        total_revenue: float,
    ) -> List[Dict[str, Any]]:

        risks = []

        for supplier, revenue in (
            revenue_by_supplier.items()
        ):

            share = (
                revenue / total_revenue * 100
            )

            if share < self.DEPENDENCY_THRESHOLD:
                continue

            level = (
                "critique"
                if share >= self.CRITICAL_THRESHOLD
                else "eleve"
            )

            client_count = len(
                clients_by_supplier.get(
                    supplier,
                    set(),
                )
            )

            risks.append(
                {
                    "type": (
                        "supplier_dependency"
                    ),
                    "severity": level,
                    "title": (
                        "Dependance "
                        f"fournisseur : {supplier}"
                    ),
                    "detail": (
                        f"{share:.1f} % du CA "
                        f"({revenue:,.2f} \u20ac) "
                        "repose sur ce "
                        "fournisseur, "
                        f"reparti sur "
                        f"{client_count} client(s)."
                    ),
                    "supplier": supplier,
                    "revenue": round(revenue, 2),
                    "share": round(share, 2),
                    "client_count": (
                        client_count
                    ),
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

            if (
                share
                < self.CONCENTRATION_THRESHOLD
            ):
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
        clients_by_supplier: Dict[str, set],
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
                    "revenue": round(
                        revenue,
                        2,
                    ),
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
                    "client_count": len(
                        clients_by_supplier.get(
                            supplier,
                            set(),
                        )
                    ),
                }
            )

        return table

    def _empty(
        self,
    ) -> Dict[str, Any]:

        return {
            "opportunities": [],
            "risks": [],
            "revenue": 0.0,
            "commission": 0.0,
            "commission_rate": 0.0,
            "supplier_dependency": [],
            "has_dates": False,
            "reference_period": "",
        }
