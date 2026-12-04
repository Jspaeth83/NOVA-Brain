"""
Detection d'opportunites et de risques commerciaux reels.

AXE TEMPOREL : la DATE DE COMMANDE uniquement.

Dans un suivi ou les commandes impayees sont decalees d'un mois sur
l'autre, la colonne "Mois" indique quand la ligne a ete pointee.
Un fournisseur peut donc afficher +188 % sur cet axe alors que ses
ventes ont en realite chute de 97 %. Toutes les analyses de
tendance portent donc sur la date de commande, jamais sur le
mois de pointage.

REcul MINIMUM : une tendance ne s'affirme pas sur deux points.
Un fournisseur doit avoir au moins 6 mois d'historique, sinon
aucune croissance n'est annoncee pour lui : le moteur se tait
plutot que d'inventer une direction.

ARBITRAGE : une meme detection ne doit pas produire deux conseils
contradictoires. Chaque opportunite et chaque risque porte une
"counter_key" ; quand deux entrees partagent la meme cle et que
l'une est un risque, le risque l'emporte.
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

    #
    # Un trend n'est affirme qu'avec assez de recul.
    #

    MIN_MONTHS_FOR_TREND = 6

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
                timeline["inactive"]
            )

        #
        # ARBITRAGE : quand une opportunite et un risque portent la
        # meme contre-cle, le risque l'emporte. On ne dit pas a
        # l'utilisateur de developper et de reduire le meme
        # fournisseur dans le meme plan.
        #

        arbitrage = self._arbitrate(
            opportunities,
            risks,
        )

        return {
            "opportunities": arbitrage[
                "opportunities"
            ],
            "risks": arbitrage["risks"],
            "arbitrated": arbitrage[
                "removed"
            ],
            "revenue": round(total_revenue, 2),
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
            "has_dates": bool(timeline),
            "reference_period": (
                timeline["reference"]
                if timeline
                else ""
            ),
            "timeline_axis": (
                "date de commande"
            ),
            "suppliers_without_history": (
                timeline[
                    "without_history"
                ]
                if timeline
                else []
            ),
        }

    #
    # --------------------------------------------------
    # Arbitrage

    def _arbitrate(
        self,
        opportunities,
        risks,
    ) -> Dict[str, Any]:

        risk_keys = {
            item.get("counter_key")
            for item in risks
            if item.get("counter_key")
        }

        kept_opportunities = []

        removed = []

        for item in opportunities:

            key = item.get("counter_key")

            if key and key in risk_keys:

                removed.append(
                    {
                        "type": item.get("type"),
                        "title": item.get(
                            "title"
                        ),
                        "reason": (
                            "contredit par un risque "
                            "sur le meme sujet"
                        ),
                    }
                )

                continue

            kept_opportunities.append(item)

        for item in risks:

            if item.get("counter_key") in (
                risk_keys
            ):

                counterparts = [
                    other
                    for other in removed
                    if other.get("type")
                ]

                if counterparts and not item.get(
                    "opposed_to"
                ):

                    item["opposed_to"] = True

        return {
            "opportunities": kept_opportunities,
            "risks": risks,
            "removed": removed,
        }

    #
    # --------------------------------------------------
    # Analyse temporelle (date de commande)

    def _sale_period(
        self,
        sale,
    ) -> str:

        period = getattr(
            sale,
            "period",
            "",
        )

        if period:

            return period

        return getattr(
            sale,
            "tracking_period",
            "",
        )

    def _key(
        self,
        period: str,
    ):

        try:

            return (
                int(period[0:4]),
                int(period[5:7]),
            )

        except (
            ValueError,
            IndexError,
        ):

            return None

    def _timeline_analysis(
        self,
        sales,
    ):

        keys = sorted(
            {
                self._key(
                    self._sale_period(sale)
                )
                for sale in sales
                if self._key(
                    self._sale_period(sale)
                )
            }
        )

        if len(keys) < 2:

            return None

        reference = keys[-1]

        def month_index(key) -> int:

            return key[0] * 12 + key[1]

        reference_index = month_index(reference)

        by_supplier = defaultdict(
            lambda: defaultdict(float)
        )

        by_client = defaultdict(
            lambda: defaultdict(float)
        )

        for sale in sales:

            key = self._key(
                self._sale_period(sale)
            )

            if key is None:
                continue

            if sale.supplier:

                by_supplier[
                    sale.supplier
                ][key] += sale.revenue

            by_client[
                sale.client
            ][key] += sale.revenue

        growth = []

        without_history = []

        for supplier, months in (
            by_supplier.items()
        ):

            #
            # Recul insuffisant : aucune tendance annoncee.
            #

            if len(months) < self.MIN_MONTHS_FOR_TREND:

                without_history.append(
                    {
                        "supplier": supplier,
                        "months": len(months),
                    }
                )

                continue

            found = self._supplier_trend(
                supplier,
                months,
                reference,
                reference_index,
                month_index,
            )

            if found:

                growth.append(found)

        inactive = []

        grand_total = sum(
            sum(value.values())
            for value in by_client.values()
        )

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
                        "Aucune commande "
                        f"depuis {gap} mois "
                        "(date de commande). "
                        f"CA total : "
                        f"{annual:,.2f} EUR."
                    ),
                    "client": client,
                    "revenue": round(
                        annual,
                        2,
                    ),
                    "share": (
                        round(
                            annual
                            / grand_total
                            * 100,
                            2,
                        )
                        if grand_total > 0
                        else 0.0
                    ),
                    "months_inactive": gap,
                    "counter_key": (
                        f"client:{client}"
                    ),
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
                f"{reference[0]}-"
                f"{reference[1]:02d}"
            ),
            "growth": growth,
            "inactive": inactive[:10],
            "without_history": (
                without_history
            ),
        }

    def _supplier_trend(
        self,
        supplier: str,
        months,
        reference: tuple,
        reference_index: int,
        month_index,
    ) -> Dict[str, Any] | None:

        """
        Compare le dernier mois a la moyenne des trois precedents.
        Ne parle que si le dernier mois est significatif : un mois
        presque vide ne fonde aucune conclusion.
        """

        current = months.get(reference, 0.0)

        if current <= 0:

            return None

        previous_total = 0.0

        previous_months = 0

        for key, value in months.items():

            gap = (
                reference_index
                - month_index(key)
            )

            if 1 <= gap <= 3:

                previous_total += value

                previous_months += 1

        if previous_months == 0 or previous_total <= 0:

            return None

        previous_average = (
            previous_total / previous_months
        )

        #
        # Le mois courant doit peser au moins la moitie de la
        # moyenne : sinon la variation vient d'un mois anormal, pas
        # d'une tendance.
        #

        if current < previous_average * 0.5:

            return None

        variation = (
            (current - previous_average)
            / previous_average
            * 100
        )

        if variation < self.GROWTH_THRESHOLD:

            return None

        return {
            "type": "supplier_growth",
            "priority": 1,
            "title": (
                f"Croissance : {supplier}"
            ),
            "detail": (
                f"+{variation:.0f} % sur le "
                "dernier mois par rapport a "
                "la moyenne des "
                f"{previous_months} mois "
                "precedents, sur la date "
                "de commande "
                f"({current:,.2f} EUR contre "
                f"{previous_average:,.2f} EUR)."
            ),
            "client": "",
            "supplier": supplier,
            "revenue": round(current, 2),
            "impact": round(
                current - previous_average,
                2,
            ),
            "growth": round(variation, 2),
            "counter_key": (
                f"supplier:{supplier}"
            ),
        }

    #
    # --------------------------------------------------
    # Opportunites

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
                        f"{revenue:,.2f} EUR de CA "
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
                    "counter_key": (
                        f"client:{client}"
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

            suppliers = suppliers_by_client.get(
                client,
                set(),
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
                        f"({revenue:,.2f} EUR)."
                    ),
                    "client": client,
                    "supplier": supplier,
                    "revenue": round(revenue, 2),
                    "impact": round(
                        revenue * 0.10,
                        2,
                    ),
                    "counter_key": (
                        f"client:{client}"
                    ),
                }
            )

        return opportunities[:10]

    #
    # --------------------------------------------------
    # Risques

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
                        f"({revenue:,.2f} EUR) "
                        "repose sur ce "
                        "fournisseur, reparti "
                        f"sur {client_count} "
                        "client(s)."
                    ),
                    "supplier": supplier,
                    "revenue": round(revenue, 2),
                    "share": round(share, 2),
                    "client_count": (
                        client_count
                    ),
                    "counter_key": (
                        f"supplier:{supplier}"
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
                        f"({revenue:,.2f} EUR) "
                        "depend de ce client."
                    ),
                    "client": client,
                    "revenue": round(revenue, 2),
                    "share": round(share, 2),
                    "counter_key": (
                        f"client:{client}"
                    ),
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
                    "client_count": len(
                        clients_by_supplier.get(
                            supplier,
                            set(),
                        )
                    ),
                }
            )

        return table

    def _empty(self) -> Dict[str, Any]:

        return {
            "opportunities": [],
            "risks": [],
            "arbitrated": [],
            "revenue": 0.0,
            "commission": 0.0,
            "commission_rate": 0.0,
            "supplier_dependency": [],
            "has_dates": False,
            "reference_period": "",
            "timeline_axis": "date de commande",
            "suppliers_without_history": [],
        }
