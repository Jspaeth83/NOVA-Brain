"""
Routes /actions : le plan d'action commercial.

C'est la reponse a "Que dois-je faire aujourd'hui ?" :
les detections reelles du moteur sont converties en actions
datees, priorisees et argumentees.

L'emplacement des donnees vient de Workspace : jamais d'un chemin
relatif. L'ancien code declarait VAULT_PATH = "vault", ce qui
faisait lire le dossier du projet au lieu du dossier applicatif.
"""

from fastapi import APIRouter

from backend.core.brain.action_planner import (
    ActionPlanner,
)
from backend.core.memory.universal_memory_builder_v3 import (
    UniversalMemoryBuilderV3,
)
from backend.core.storage.workspace import (
    Workspace,
)
from backend.intelligence.opportunity_detector import (
    OpportunityDetector,
)

router = APIRouter()


def _vault_path():

    return str(Workspace.current().root())


def _detect():

    builder = UniversalMemoryBuilderV3(
        _vault_path()
    )

    memory = builder.build()

    detection = OpportunityDetector().detect(
        getattr(memory, "sales", [])
    )

    return builder, memory, detection


def _plan(builder, detection):

    """
    Construit le plan avec tous les elements dont le planificateur
    a besoin pour proposer des gestes concrets.
    """

    dependency = detection.get(
        "supplier_dependency",
        [],
    )

    shares = {
        row["supplier"]: row.get(
            "share",
            0.0,
        )
        for row in dependency
    }

    return ActionPlanner().build(
        detection["opportunities"],
        detection["risks"],
        portfolio=builder.portfolio,
        supplier_shares=shares,
        dependency_table=dependency,
    )


@router.get("/actions")
def get_actions():

    builder, memory, detection = _detect()

    plan = _plan(builder, detection)

    plan["reference_period"] = detection[
        "reference_period"
    ]

    plan["has_dates"] = detection["has_dates"]

    plan["timeline_axis"] = detection.get(
        "timeline_axis",
        "date de commande",
    )

    plan["arbitrated"] = detection.get(
        "arbitrated",
        [],
    )

    plan["suppliers_without_history"] = (
        detection.get(
            "suppliers_without_history",
            [],
        )
    )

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

    plan = _plan(builder, detection)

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
