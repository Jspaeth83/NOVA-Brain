from backend.core.brain.scoring_engine import (
    ScoringEngine,
)

from backend.core.brain.opportunity_engine import (
    OpportunityEngine,
)

from backend.core.brain.recommendation_engine import (
    RecommendationEngine,
)


class NovaBrain:

    def __init__(self):

        self.scoring_engine = (
            ScoringEngine()
        )

        self.opportunity_engine = (
            OpportunityEngine()
        )

        self.recommendation_engine = (
            RecommendationEngine()
        )

    def analyze(self, memory):

        top_clients = (
            self.scoring_engine
            .score_clients(
                memory.opportunities
            )
        )

        top_suppliers = (
            self.scoring_engine
            .score_suppliers(
                memory.opportunities
            )
        )

        opportunities = (
            self.opportunity_engine
            .top_clients(
                memory.opportunities
            )
        )

        recommendations = (
            self.recommendation_engine
            .generate(
                memory.opportunities
            )
        )

        return {
            "clients": len(
                memory.clients
            ),
            "suppliers": len(
                memory.suppliers
            ),
            "opportunities": len(
                memory.opportunities
            ),
            "total_revenue": getattr(
                memory,
                "total_revenue",
                0,
            ),
            "total_commission": getattr(
                memory,
                "total_commission",
                0,
            ),
            "top_clients": top_clients[:5],
            "top_suppliers": top_suppliers[:5],
            "opportunities_list": opportunities[:5],
            "recommendations": recommendations[:5],
        }