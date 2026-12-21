"""Financial metrics from recorded facts, without invented zero values."""

from backend.core.memory.business_fact_type import BusinessFactType


class FinancialIntelligence:
    def analyze(self, registry) -> dict:
        revenues = registry.by_type(BusinessFactType.REVENUE.value)
        commissions = registry.by_type(BusinessFactType.COMMISSION.value)
        objectives = registry.by_type(BusinessFactType.OBJECTIVE.value)

        def total_or_none(facts):
            if not facts:
                return None
            return sum(float(fact.value) for fact in facts)

        total_revenue = total_or_none(revenues)
        total_commission = total_or_none(commissions)
        total_objective = total_or_none(objectives)
        achievement_rate = None
        if total_revenue is not None and total_objective is not None and total_objective > 0:
            achievement_rate = round(total_revenue / total_objective * 100, 2)

        return {
            "total_revenue": total_revenue,
            "total_commission": total_commission,
            "total_objective": total_objective,
            "achievement_rate": achievement_rate,
        }
