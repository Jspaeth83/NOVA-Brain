"""
Routes /briefing : le resume parlable de la situation.

Sert l'assistant vocal de l'interface : une phrase courte, construite
sur les donnees reelles, que le navigateur lit a voix haute avec sa
propre synthese (gratuite, aucune cle).

Le calendrier et la messagerie sont optionnels : s'ils ne sont pas
connectes, le briefing reste juste et les omet.
"""

from fastapi import APIRouter

from backend.core.brain.action_planner import (
    ActionPlanner,
)
from backend.core.briefing.briefing_builder import (
    BriefingBuilder,
)
from backend.core.memory.universal_memory_builder_v3 import (
    UniversalMemoryBuilderV3,
)
from backend.intelligence.opportunity_detector import (
    OpportunityDetector,
)

router = APIRouter()

VAULT_PATH = "vault"


@router.get("/briefing")
def get_briefing():

    builder = UniversalMemoryBuilderV3(
        VAULT_PATH
    )

    memory = builder.build()

    detection = OpportunityDetector().detect(
        getattr(memory, "sales", [])
    )

    shares = {
        row["supplier"]: row["share"]
        for row in detection.get(
            "supplier_dependency",
            [],
        )
    }

    plan = ActionPlanner().build(
        detection["opportunities"],
        detection["risks"],
        portfolio=builder.portfolio,
        supplier_shares=shares,
    )

    commissions = {
        "total_settled": getattr(
            builder,
            "commission_settled",
            0.0,
        ),
        "total_pending": round(
            detection["commission"]
            - getattr(
                builder,
                "commission_settled",
                0.0,
            ),
            2,
        ),
    }

    return BriefingBuilder().build(
        memory=memory,
        detection=detection,
        plan=plan,
        commissions=commissions,
    )
