"""Commercial signals derived only from imported sales transactions.

This detector never invents incremental turnover or projected commissions.
Concentration and inactivity are observations, not guaranteed outcomes.
"""
from collections import defaultdict
from datetime import date
from math import isfinite
from typing import Any

from backend.intelligence.analysis_thresholds import (
    load_analysis_thresholds,
    validate_analysis_thresholds,
)

class OpportunityDetector:
    def __init__(self, thresholds=None):
        self.thresholds = (
            load_analysis_thresholds()
            if thresholds is None
            else validate_analysis_thresholds(thresholds)
        )

    @staticmethod
    def _severity(value, warning, critical):
        if critical is not None and value >= critical:
            return "critique"
        if warning is not None and value >= warning:
            return "eleve"
        return ""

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
                severity = self._severity(
                    share,
                    self.thresholds["supplier_dependency_warning_pct"],
                    self.thresholds["supplier_dependency_critical_pct"],
                )
                if severity:
                    risks.append({
                        "type": "supplier_dependency", "severity": severity,
                        "title": f"Concentration fournisseur : {supplier}",
                        "detail": f"{share:.1f} % du chiffre d'affaires analysé ({revenue:,.2f} EUR) concerne ce fournisseur.",
                        "supplier": supplier, "revenue": round(revenue, 2),
                        "share": round(share, 2), "client_count": len(clients_by_supplier[supplier]),
                        "counter_key": f"supplier:{supplier}",
                    })
            for client, revenue in by_client.items():
                share = revenue / total_revenue * 100
                severity = self._severity(
                    share,
                    self.thresholds["client_concentration_warning_pct"],
                    self.thresholds["client_concentration_critical_pct"],
                )
                if severity:
                    risks.append({
                        "type": "client_concentration", "severity": severity,
                        "title": f"Concentration client : {client}",
                        "detail": f"{share:.1f} % du chiffre d'affaires analysé ({revenue:,.2f} EUR) concerne ce client.",
                        "client": client, "revenue": round(revenue, 2),
                        "share": round(share, 2), "counter_key": f"client:{client}",
                    })
        dependency.sort(key=lambda row: row["revenue"], reverse=True)

        # Inactivity is measured relative to the last imported order month,
        # not the current date, which may be far beyond the available history.
        reference = max(periods) if periods else None
        inactive_warning = self.thresholds["inactive_months_warning"]
        inactive_critical = self.thresholds["inactive_months_critical"]
        if reference and len(periods) >= 2 and (
            inactive_warning is not None or inactive_critical is not None
        ):
            ref_index = reference[0] * 12 + reference[1]
            for client, months in client_months.items():
                last = max(months)
                gap = ref_index - (last[0] * 12 + last[1])
                severity = self._severity(
                    gap,
                    inactive_warning,
                    inactive_critical,
                )
                if severity:
                    revenue = by_client[client]
                    risks.append({
                        "type": "inactive_client", "severity": severity,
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
