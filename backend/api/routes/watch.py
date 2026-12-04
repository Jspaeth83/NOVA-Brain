"""
Routes /watch : veille informative.

Repond a : "qu'est-ce qui bouge sur mes marches cette semaine ?"

Les signaux sont croises avec les fournisseurs, maisons et
clients reellement presents dans la memoire, de sorte qu'un
article concernant une marque representee remonte en priorite.
"""

from fastapi import APIRouter

from backend.core.memory.universal_memory_builder_v3 import (
    UniversalMemoryBuilderV3,
)
from backend.intelligence.market_watch import (
    MarketWatch,
)

router = APIRouter()

VAULT_PATH = "vault"


@router.get("/watch")
def get_watch():

    builder = UniversalMemoryBuilderV3(
        VAULT_PATH
    )

    memory = builder.build()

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

    watch = MarketWatch(VAULT_PATH)

    result = watch.collect(
        suppliers=suppliers,
        houses=houses,
        clients=clients,
    )

    result["suppliers_checked"] = len(
        suppliers
    )

    result["houses_checked"] = len(houses)

    result["clients_checked"] = len(
        clients
    )

    return result


@router.get("/watch/config")
def get_watch_config():

    watch = MarketWatch(VAULT_PATH)

    return {
        "config_path": str(watch.path),
        "exists": watch.path.exists(),
        "active": watch.config,
        "expected_shape": (
            watch.template()
        ),
    }
