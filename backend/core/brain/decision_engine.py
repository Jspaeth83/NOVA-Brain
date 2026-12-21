"""Commercial decision ranking. No example customers or suppliers in production code."""
from dataclasses import dataclass
from typing import List
import math


@dataclass
class Recommendation:
    type: str
    priority: int
    title: str
    reason: str
    action: str
    potential: float


class DecisionEngine:
    """Rank only opportunities supplied by the upstream intelligence engine."""

    def analyze(self, opportunities: List[dict]) -> List[Recommendation]:
        recommendations: List[Recommendation] = []
        for item in opportunities:
            if not isinstance(item, dict):
                continue
            title = str(item.get("title") or "").strip()
            action = str(item.get("action") or "").strip()
            reason = str(item.get("reason") or "").strip()
            if not title or not action or not reason:
                continue
            try:
                potential = float(item.get("potential") or 0)
                priority = int(item.get("priority") or 0)
            except (TypeError, ValueError, OverflowError):
                continue
            if not math.isfinite(potential):
                continue
            if potential > 10000:
                priority += 3
            elif potential > 5000:
                priority += 2
            elif potential > 1000:
                priority += 1
            recommendations.append(Recommendation(
                type=str(item.get("type") or "opportunity"),
                priority=priority, title=title, reason=reason,
                action=action, potential=potential,
            ))
        return sorted(recommendations, key=lambda row: (row.priority, row.potential), reverse=True)
