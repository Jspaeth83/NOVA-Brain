"""Commercial signals derived only from imported sales transactions.

This detector never invents incremental turnover or projected commissions.
Concentration and inactivity are observations, not guaranteed outcomes.
"""
from collections import defaultdict
from datetime import date
from math import isfinite
from typing import Any


class OpportunityDetector:
    DEPENDENCY_THRESHOLD = 25.0
    CRITICAL_THRESHOLD = 40.0
    CONCENTRATION_THRESHOLD = 10.0
    INACTIVE_MONTHS = 3
    MIN_MONTHS_FOR_TREND = 6
    GROWTH_THRESHOLD = 20.0

    @staticmethod
    def _period(value):
        if not isinstance(value, str) or len(value) < 7:
            return None
        try:
            year, month = int(value[:4]), int(value[5:7])
            if 1 <= month <= 12 and 1900 <= year <= 2200:
                return (year, month)
        except ValueError:
            pass
        return None

    @staticmethod
    def _empty():
        return {
            "opportunities": [], "risks": [], "arbitrated": [],
            "revenue": 0.0, "commission": 0.0, "commission_rate": None,
            "supplier_dependency": [], "has_dates": False,
            "reference_period": "", "timeline_axis": "date de commande",
            "suppliers_without_history": [],
        }

    def detect(self, sales) -> dict[str, Any]:
        valid = []
        for sale in sales or []:
            client = str(getattr(sale, "client", "") or "").strip()
            if not client:
                continue
            try:
                revenue = float(getattr(sale, "revenue", 0) or 0)
                commission = float(getattr(sale, "commission", 0) or 0)
            except (TypeError, ValueError, OverflowError):
                continue
            if not (isfinite(revenue) and isfinite(commission)):
                continue
            valid.append((sale, client, revenue, commission))
        if not valid:
            return self._empty()

        total_revenue = sum(row[2] for row in valid)
        total_commission = sum(row[3] for row in valid)
        by_supplier = defaultdict(float)
        commissions = defaultdict(float)
        by_client = defaultdict(float)
        clients_by_supplier = defaultdict(set)
        client_months = defaultdict(dict)
        periods = set()
        for sale, client, revenue, commission in valid:
            by_client[client] += revenue
            supplier = str(getattr(sale, "supplier", "") or "").strip()
            if supplier:
                by_supplier[supplier] += revenue
                commissions[supplier] += commission
                clients_by_supplier[supplier].add(client)
            # No fallback to tracking_period: it is not an order date.
            period = self._period(getattr(sale, "period", ""))
            if period:
                periods.add(period)
                client_months[client][period] = client_months[client].get(period, 0.0) + revenue

        dependency = []
        risks = []
        if total_revenue > 0:
            for supplier, revenue in by_supplier.items():
                share = revenue / total_revenue * 100
                dependency.append({
                    "supplier": supplier, "revenue": round(revenue, 2),
                    "commission": round(commissions[supplier], 2),
                    "share": round(share, 2),
                    "client_count": len(clients_by_supplier[supplier]),
                })
                if share >= self.DEPENDENCY_THRESHOLD:
                    risks.append({
                        "type": "supplier_dependency", "severity": "critique" if share >= self.CRITICAL_THRESHOLD else "eleve",
                        "title": f"Concentration fournisseur : {supplier}",
                        "detail": f"{share:.1f} % du chiffre d'affaires analysé ({revenue:,.2f} EUR) concerne ce fournisseur.",
                        "supplier": supplier, "revenue": round(revenue, 2),
                        "share": round(share, 2), "client_count": len(clients_by_supplier[supplier]),
                        "counter_key": f"supplier:{supplier}",
                    })
            for client, revenue in by_client.items():
                share = revenue / total_revenue * 100
                if share >= self.CONCENTRATION_THRESHOLD:
                    risks.append({
                        "type": "client_concentration", "severity": "critique" if share >= 20 else "eleve",
                        "title": f"Concentration client : {client}",
                        "detail": f"{share:.1f} % du chiffre d'affaires analysé ({revenue:,.2f} EUR) concerne ce client.",
                        "client": client, "revenue": round(revenue, 2),
                        "share": round(share, 2), "counter_key": f"client:{client}",
                    })
        dependency.sort(key=lambda row: row["revenue"], reverse=True)

        # Inactivity is measured relative to the last imported order month,
        # not the current date, which may be far beyond the available history.
        reference = max(periods) if periods else None
        if reference and len(periods) >= 2:
            ref_index = reference[0] * 12 + reference[1]
            for client, months in client_months.items():
                last = max(months)
                gap = ref_index - (last[0] * 12 + last[1])
                if gap >= self.INACTIVE_MONTHS:
                    revenue = by_client[client]
                    risks.append({
                        "type": "inactive_client", "severity": "critique" if gap >= 6 else "eleve",
                        "title": f"Absence de commandes observée : {client}",
                        "detail": f"Aucune commande identifiée depuis {gap} mois dans les données importées. CA historique : {revenue:,.2f} EUR.",
                        "client": client, "revenue": round(revenue, 2),
                        "months_inactive": gap, "counter_key": f"client:{client}",
                    })
        return {
            "opportunities": [], "risks": risks, "arbitrated": [],
            "revenue": round(total_revenue, 2),
            "commission": round(total_commission, 2),
            "commission_rate": round(total_commission / total_revenue * 100, 2) if total_revenue > 0 else None,
            "supplier_dependency": dependency,
            "has_dates": bool(reference and len(periods) >= 2),
            "reference_period": f"{reference[0]}-{reference[1]:02d}" if reference else "",
            "timeline_axis": "date de commande",
            "suppliers_without_history": [],
        }
