"""
Routes /actions : le plan d'action commercial.

C'est la reponse a "Que dois-je faire aujourd'hui ?" :
les detections reelles du moteur sont converties en actions
datees, priorisees et argumentees.
"""

from fastapi import APIRouter

from backend.core.brain.action_planner import (
    ActionPlanner,
)
from backend.core.memory.universal_memory_builder_v3 import (
    UniversalMemoryBuilderV3,
)
from backend.intelligence.opportunity_detector import (
    OpportunityDetector,
)

router = APIRouter()

VAULT_PATH = "vault"


def _detect(vault_path: str = VAULT_PATH):

    builder = UniversalMemoryBuilderV3(
        vault_path
    )

    memory = builder.build()

    detection = OpportunityDetector().detect(
        getattr(memory, "sales", [])
    )

    return builder, memory, detection


@router.get("/actions")
def get_actions():

    builder, memory, detection = _detect()

    plan = ActionPlanner().build(
        detection["opportunities"],
        detection["risks"],
        portfolio=builder.portfolio,
    )

    plan["reference_period"] = detection[
        "reference_period"
    ]

    plan["has_dates"] = detection["has_dates"]

    plan["aliases_declared"] = (
        builder.aliases_declared
    )

    plan["merged"] = builder.merged

    plan["pending_merges"] = (
        builder.pending_merges
    )

    plan["portfolio_declared"] = (
        not builder.portfolio.is_empty()
    )

    return plan


@router.get("/actions/week")
def get_week_actions():

    builder, memory, detection = _detect()

    plan = ActionPlanner().build(
        detection["opportunities"],
        detection["risks"],
        portfolio=builder.portfolio,
    )

    return plan["week"]


@router.get("/portfolio")
def get_portfolio():

    builder, memory, detection = _detect()

    by_supplier = {}

    for row in detection.get(
        "supplier_dependency",
        [],
    ):

        by_supplier[
            row["supplier"]
        ] = row["revenue"]

    return {
        "declared": (
            builder.portfolio.suppliers
        ),
        "is_empty": (
            builder.portfolio.is_empty()
        ),
        "suppliers": (
            builder.portfolio.apply(
                by_supplier
            )
        ),
        "undeclared": (
            builder.portfolio.undeclared(
                by_supplier
            )
        ),
    }
