"""
Routes /watch : veille informative.

Les signaux sont croises avec les fournisseurs, maisons et clients
presents dans la memoire. L'emplacement des donnees vient de
l'espace de travail (Workspace), jamais d'un chemin relatif.
"""

from fastapi import APIRouter

from backend.core.memory.universal_memory_builder_v3 import (
    UniversalMemoryBuilderV3,
)
from backend.intelligence.market_watch import (
    MarketWatch,
)

router = APIRouter()


@router.get("/watch")
def get_watch():

    memory = UniversalMemoryBuilderV3().build()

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

    watch = MarketWatch()

    result = watch.collect(
        suppliers=suppliers,
        houses=houses,
        clients=clients,
    )

    result["suppliers_checked"] = len(suppliers)
    result["houses_checked"] = len(houses)
    result["clients_checked"] = len(clients)

    return result


@router.get("/watch/config")
def get_watch_config():

    watch = MarketWatch()

    path = watch.workspace.config_file(
        watch.CONFIG_NAME
    )

    return {
        "config_path": str(path),
        "exists": path.exists(),
        "active": watch.config,
    }
