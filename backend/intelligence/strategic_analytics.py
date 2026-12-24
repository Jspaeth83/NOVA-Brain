"""Commercial diagnostic from actual sales transactions only.

This module does not claim market trends without externally sourced market data.
It never recommends substituting suppliers merely because of concentration.
"""
from collections import defaultdict
from datetime import date
from math import isfinite
from typing import Any, Iterable


def _field(row: Any, key: str, default=None):
    return row.get(key, default) if isinstance(row, dict) else getattr(row, key, default)


def _amount(value: Any):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value):
        return None
    return float(value)


def analyze_sales(sales: Iterable[Any], *, market_evidence=None) -> dict:
    """Return reproducible metrics, evidence and next verification steps.

    Market evidence is intentionally NOT converted into an opportunity unless
    product/category, geography, period and source are independently validated.
    """
    valid = []
    rejected = 0
    for row in sales or []:
        client = str(_field(row, "client", "") or "").strip()
        supplier = str(_field(row, "supplier", "") or "").strip()
        revenue = _amount(_field(row, "revenue"))
        if not client or not supplier or revenue is None or revenue < 0:
            rejected += 1
            continue
        valid.append({"client": client, "supplier": supplier, "revenue": revenue,
                      "commission": _amount(_field(row, "commission")),
                      "period": str(_field(row, "period", "") or ""),
                      "source": str(_field(row, "source_document", "") or "")})

    if not valid:
        return {"status": "insufficient_data", "transactions": 0, "rejected_rows": rejected,
                "supplier_concentration": [], "client_concentration": [],
                "client_supplier_matrix": [], "monthly_revenue": [], "recommendations": [],
                "limitations": ["Aucune vente exploitable avec client, fournisseur et montant."]}

    by_supplier = defaultdict(float)
    by_client = defaultdict(float)
    by_pair = defaultdict(lambda: {"revenue": 0.0, "sources": set(), "periods": set(), "commission": 0.0, "commission_known": 0})
    by_month = defaultdict(float)
    total = 0.0
    sources = set()
    for row in valid:
        value = row["revenue"]
        total += value
        by_supplier[row["supplier"]] += value
        by_client[row["client"]] += value
        pair = by_pair[(row["client"], row["supplier"])]
        pair["revenue"] += value
        if row["source"]:
            pair["sources"].add(row["source"])
            sources.add(row["source"])
        if row["period"]:
            pair["periods"].add(row["period"])
            if len(row["period"]) == 7 and row["period"][4] == "-" and row["period"][:4].isdigit() and row["period"][5:].isdigit() and 1 <= int(row["period"][5:]) <= 12:
                by_month[row["period"]] += value
        if row["commission"] is not None:
            pair["commission"] += row["commission"]
            pair["commission_known"] += 1

    def ranking(values, label):
        return [{label: key, "revenue": round(amount, 2),
                 "share_pct": round(100 * amount / total, 2) if total > 0 else None}
                for key, amount in sorted(values.items(), key=lambda item: (-item[1], item[0]))]

    matrix = [{"client": client, "supplier": supplier,
               "revenue": round(info["revenue"], 2),
               "client_share_pct": round(100 * info["revenue"] / by_client[client], 2) if by_client[client] else None,
               "commission_observed": round(info["commission"], 2) if info["commission_known"] else None,
               "commission_coverage_rows": info["commission_known"],
               "periods": sorted(info["periods"]), "sources": sorted(info["sources"])}
              for (client, supplier), info in by_pair.items()]
    matrix.sort(key=lambda item: (-item["revenue"], item["client"], item["supplier"]))

    recommendations = []
    for supplier, amount in sorted(by_supplier.items(), key=lambda item: -item[1]):
        share = amount / total if total else 0
        if share >= .5 and len(by_supplier) > 1:
            evidence = sorted({source for (client, name), info in by_pair.items() if name == supplier for source in info["sources"]})
            recommendations.append({
                "type": "concentration_review", "priority": "review", "supplier": supplier,
                "observation": f"{share:.1%} du chiffre d'affaires observe depend de ce fournisseur.",
                "action": "Examiner conditions contractuelles, delais, ruptures et exposition client avant toute decision.",
                "not_recommended": "Aucune substitution fournisseur sans correspondance prouvee des produits et canaux.",
                "source_documents": evidence,
                "confidence": "documented" if evidence else "unverified_source",
                "estimated_gain": None,
            })
    if not sources:
        recommendations = []

    limitations = []
    if rejected:
        limitations.append(f"{rejected} ligne(s) exclue(s) pour donnees incompletes ou invalides.")
    if not sources:
        limitations.append("Sources documentaires absentes : aucune recommandation actionnable publiee.")
    if not by_month:
        limitations.append("Periodes mensuelles insuffisantes pour analyser les tendances temporelles.")
    limitations.append("Les tendances de marche externes exigent des sources datees, une categorie produit et une zone geographique comparables.")
    return {"status": "observed", "transactions": len(valid), "rejected_rows": rejected,
            "revenue_total": round(total, 2), "suppliers": len(by_supplier), "clients": len(by_client),
            "supplier_concentration": ranking(by_supplier, "supplier"),
            "client_concentration": ranking(by_client, "client"),
            "client_supplier_matrix": matrix,
            "monthly_revenue": [{"period": period, "revenue": round(value, 2)} for period, value in sorted(by_month.items())],
            "recommendations": recommendations, "limitations": limitations,
            "external_market_evidence_used": False}
