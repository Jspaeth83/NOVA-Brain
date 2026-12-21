"""Source-backed commercial action planner.

No estimated financial gains, arbitrary deadlines or invented commercial
conditions. Every displayed action must carry a verifiable input signal.
"""
from datetime import date
from typing import Any, Dict, Optional


class ActionPlanner:
    def build(
        self, opportunities, risks, reference: Optional[date] = None,
        portfolio=None, supplier_shares=None, dependency_table=None,
        supplier_clients=None, signals=None,
    ) -> Dict[str, Any]:
        actions = []
        for risk in risks or []:
            action = self._from_detection(risk, "risque")
            if action:
                actions.append(action)
        for opportunity in opportunities or []:
            action = self._from_detection(opportunity, "opportunite")
            if action:
                actions.append(action)
        for signal in signals or []:
            action = self._from_signal(signal)
            if action:
                actions.append(action)
        # Only stable, evidence-backed ordering; no artificial monetary score.
        actions.sort(key=lambda item: (item["priority"] != "haute", item["title"].casefold()))
        for rank, action in enumerate(actions, 1):
            action["rank"] = rank
        week = actions[:5]
        kind_counts = {}
        origin_counts = {}
        for action in actions:
            kind_counts[action["kind"]] = kind_counts.get(action["kind"], 0) + 1
            origin_counts[action["origin"]] = origin_counts.get(action["origin"], 0) + 1
        return {
            "week": {"label": "Actions à examiner", "actions": week, "count": len(week)},
            "all_actions": actions,
            "total_actions": len(actions),
            "priority_count": sum(action["priority"] == "haute" for action in actions),
            "estimated_potential": None,
            "kind_counts": kind_counts,
            "origin_counts": origin_counts,
        }

    def _from_detection(self, item, category):
        if not isinstance(item, dict):
            return None
        title = str(item.get("title") or "").strip()
        detail = str(item.get("detail") or "").strip()
        if not title or not detail or not (item.get("client") or item.get("supplier")):
            return None
        severity = str(item.get("severity") or "")
        priority = "haute" if severity == "critique" else "moyenne"
        # The evidence is a calculation produced by the detector, not an
        # assumed increase in turnover or a promise of future revenue.
        evidence = {"title": title, "media": "Données commerciales analysées", "date": "", "url": "", "lang": "fr", "translatable": False, "evidence": detail}
        return self._action(
            kind=category, origin="donnees", title=title, why=detail,
            gesture="Vérifier les données sources avant toute décision.",
            argument="", priority=priority, sources=[evidence],
            target=str(item.get("client") or item.get("supplier") or ""),
            target_type="client" if item.get("client") else "supplier",
        )

    def _from_signal(self, signal):
        if not isinstance(signal, dict) or not signal.get("our_business"):
            return None
        link = str(signal.get("link") or signal.get("source_url") or "").strip()
        title = str(signal.get("title") or "").strip()
        if not title or not link.startswith(("https://", "http://")):
            return None
        target = next((str(value) for field in ("suppliers", "clients", "houses") for value in (signal.get(field) or []) if value), "")
        if not target:
            return None
        evidence = {"title": title, "media": signal.get("source", ""), "date": signal.get("date", ""), "url": link, "lang": signal.get("lang", "fr"), "translatable": bool(signal.get("translatable")), "evidence": signal.get("summary", "")}
        return self._action(
            kind="veille", origin="veille", title=f"Vérifier : {title}",
            why=str(signal.get("summary") or ""),
            gesture="Consulter la publication d'origine et vérifier sa pertinence.",
            argument="", priority="moyenne", sources=[evidence],
            target=target, target_type="entite",
        )

    @staticmethod
    def _action(*, kind, origin, title, why, gesture, argument, priority, sources, target, target_type):
        cleaned = [source for source in sources if source.get("url") or source.get("evidence")]
        if not cleaned:
            return None
        return {
            "kind": kind, "origin": origin, "target": target,
            "target_type": target_type, "title": title, "why": why,
            "gesture": gesture, "argument": argument,
            "potential": None, "potential_verified": False,
            "priority": priority, "due": "", "due_label": "",
            "score": None, "sources": cleaned, "has_sources": True,
        }
