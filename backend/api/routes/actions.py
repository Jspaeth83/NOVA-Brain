"""
Routes /actions : le plan d'action commercial.

Le plan croise deux origines :

  - les ventes : croissance, dependance, clients inactifs ;
  - la veille  : articles qui touchent un fournisseur, une maison
                 ou un client.

Chaque action porte ses sources : pour la veille le lien vers
l'article d'origine, pour les ventes les chiffres qui la fondent.

La memoire vient du cache partage : elle n'est plus recalculee a
chaque appel, ce qui rend l'ouverture des onglets instantanee.
"""

from fastapi import APIRouter

from backend.core.brain.action_planner import (
    ActionPlanner,
)
from backend.core.memory.memory_cache import (
    MemoryCache,
)
from backend.intelligence.market_watch import (
    MarketWatch,
)
from backend.intelligence.opportunity_detector import (
    OpportunityDetector,
)

router = APIRouter()


def _detect():

    memory = MemoryCache.memory()

    builder = MemoryCache.last_builder()

    detection = OpportunityDetector().detect(
        getattr(memory, "sales", [])
    )

    return builder, memory, detection


def _signals(memory):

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

    portfolio = getattr(
        builder, "portfolio", None
    )

    return ActionPlanner().build(
        detection["opportunities"],
        detection["risks"],
        portfolio=portfolio,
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

    portfolio = getattr(
        builder, "portfolio", None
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

    plan["aliases_declared"] = getattr(
        builder, "aliases_declared", 0
    )

    plan["merged"] = getattr(
        builder, "merged", []
    )

    plan["pending_merges"] = getattr(
        builder, "pending_merges", []
    )

    plan["portfolio_declared"] = (
        portfolio is not None
        and not portfolio.is_empty()
    )

    plan["vault_path"] = getattr(
        builder, "vault_path", ""
    )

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

    portfolio = getattr(
        builder, "portfolio", None
    )

    by_supplier = {
        row["supplier"]: row["revenue"]
        for row in detection.get(
            "supplier_dependency",
            [],
        )
    }

    if portfolio is None:

        return {
            "declared": [],
            "is_empty": True,
            "suppliers": [],
            "undeclared": sorted(by_supplier),
        }

    return {
        "declared": portfolio.suppliers,
        "is_empty": portfolio.is_empty(),
        "suppliers": portfolio.apply(by_supplier),
        "undeclared": portfolio.undeclared(
            by_supplier
        ),
    }
