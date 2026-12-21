"""Recommendations must be supported by observed commercial evidence."""

import math


class RecommendationEngine:
    def generate(
        self,
        clients_risque,
        clients_potentiel,
        market_signals,
        seasonality_signals,
        weather_signals,
        competitive_signals,
    ):
        recommendations = []

        for client in clients_risque or []:
            if not isinstance(client, dict):
                continue
            name = client.get("client")
            days = client.get("days_since")
            if not name or isinstance(days, bool) or not isinstance(days, (int, float)) or not math.isfinite(days) or days < 0:
                continue
            evidence = client.get("source") or client.get("document_id") or client.get("evidence")
            if not evidence:
                continue
            recommendations.append({
                "priority": 1,
                "title": f"Relancer {name}",
                "reason": f"{int(days)} jours sans commande selon les données disponibles",
                "confidence": None,
                "impact": None,
                "source": evidence,
            })

        # A potential score alone does not prove an actionable opportunity.
        # External signals are not used until they are explicitly linked to
        # a client and to a verifiable source by the intelligence pipeline.
        return recommendations[:15]
