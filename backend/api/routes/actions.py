"""
Routes /actions : le plan d'action commercial.

Le plan croise deux origines :

  - les ventes : croissance, dependance, clients inactifs ;
  - la veille  : articles qui touchent un fournisseur, une maison
                 ou un client.

Chaque action porte ses sources : pour la veille le lien vers
l'article d'origine, pour les ventes les chiffres qui la fondent.
"""

from fastapi import APIRouter

from backend.core.brain.action_planner import (
    ActionPlanner,
)
from backend.core.memory.universal_memory_builder_v3 import (
    UniversalMemoryBuilderV3,
)
from backend.intelligence.market_watch import (
    MarketWatch,
)
from backend.intelligence.opportunity_detector import (
    OpportunityDetector,
)

router = APIRouter()


def _detect():

    builder = UniversalMemoryBuilderV3()

    memory = builder.build()

    detection = OpportunityDetector().detect(
        getattr(memory, "sales", [])
    )

    return builder, memory, detection


def _signals(memory):

    """
    Signaux de veille rattaches a l'activite. Une erreur reseau ne
    doit pas priver l'utilisateur de son plan : on retourne une
    liste vide et le plan reste construit sur les ventes.
    """

    try:

        suppliers = [
            item.get("name", "")
            for item in memory.suppliers
        ]

        houses = sorted(
            {
                item.get("house") or ""
                for item in memory.products
                if item.get("house")
            }
        )

        clients = [
            item.get("name", "")
            for item in memory.clients
        ]

        result = MarketWatch().collect(
            suppliers=suppliers,
            houses=houses,
            clients=clients,
        )

        return {
            "signals": result.get("signals", []),
            "sources_failed": result.get(
                "sources_failed", []
            ),
        }

    except Exception as error:

        return {
            "signals": [],
            "sources_failed": [],
            "error": type(error).__name__,
        }


def _plan(builder, detection, signals):

    dependency = detection.get(
        "supplier_dependency",
        [],
    )

    shares = {
        row["supplier"]: row.get("share", 0.0)
        for row in dependency
    }

    return ActionPlanner().build(
        detection["opportunities"],
        detection["risks"],
        portfolio=builder.portfolio,
        supplier_shares=shares,
        dependency_table=dependency,
        signals=signals,
    )


@router.get("/actions")
def get_actions():

    builder, memory, detection = _detect()

    veille = _signals(memory)

    plan = _plan(
        builder,
        detection,
        veille["signals"],
    )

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

    plan["signals_used"] = len(
        veille["signals"]
    )

    plan["sources_failed"] = veille.get(
        "sources_failed",
        [],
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

    plan["vault_path"] = builder.vault_path

    return plan


@router.get("/actions/week")
def get_week_actions():

    builder, memory, detection = _detect()

    veille = _signals(memory)

    return _plan(
        builder,
        detection,
        veille["signals"],
    )["week"]


@router.get("/portfolio")
def get_portfolio():

    builder, memory, detection = _detect()

    by_supplier = {
        row["supplier"]: row["revenue"]
        for row in detection.get(
            "supplier_dependency",
            [],
        )
    }

    return {
        "declared": builder.portfolio.suppliers,
        "is_empty": builder.portfolio.is_empty(),
        "suppliers": builder.portfolio.apply(
            by_supplier
        ),
        "undeclared": builder.portfolio.undeclared(
            by_supplier
        ),
    }
