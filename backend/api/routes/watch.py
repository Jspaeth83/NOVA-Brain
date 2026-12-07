"""
Routes /watch : veille informative et sectorielle.

    GET  /watch              les signaux du moment
    GET  /watch/sectors      le catalogue des rayons disponibles
    POST /watch/sectors      enregistre les rayons de l'utilisateur
    GET  /watch/mode         filtre ou tout afficher
    POST /watch/mode         change le mode de lecture
    GET  /watch/config       la configuration active
"""

from typing import List
from typing import Optional

from fastapi import APIRouter
from pydantic import BaseModel

from backend.core.memory.universal_memory_builder_v3 import (
    UniversalMemoryBuilderV3,
)
from backend.intelligence.market_watch import (
    MarketWatch,
)
from backend.intelligence.sector_catalog import (
    SectorCatalog,
)

router = APIRouter()


class SectorSelection(BaseModel):

    sectors: List[str] = []


class ModeSelection(BaseModel):

    show_all: bool = False


@router.get("/watch")
def get_watch(show_all: Optional[bool] = None):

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
        show_all=show_all,
    )

    result["suppliers_checked"] = len(suppliers)
    result["houses_checked"] = len(houses)
    result["clients_checked"] = len(clients)

    return result


@router.get("/watch/sectors")
def get_sectors():

    watch = MarketWatch()

    return {
        "catalog": SectorCatalog.catalog(),
        "selected": watch.config.get(
            "sectors", []
        ),
        "show_all": watch.config.get(
            "show_all", False
        ),
        "note": (
            "Choisissez vos rayons : NOVA lit les "
            "sources de veille correspondantes, "
            "francaises et anglophones."
        ),
    }


@router.post("/watch/sectors")
def post_sectors(payload: SectorSelection):

    watch = MarketWatch()

    saved = watch.set_sectors(
        payload.sectors
    )

    ignored = [
        key
        for key in payload.sectors
        if SectorCatalog.get(key) is None
    ]

    return {
        "success": saved,
        "selected": watch.config.get(
            "sectors", []
        ),
        "ignored": ignored,
        "source_count": len(
            watch.active_sources()
        ),
        "message": (
            f"{len(watch.config.get('sectors', []))} "
            "rayon(s) enregistre(s)."
        ),
    }


@router.get("/watch/mode")
def get_mode():

    watch = MarketWatch()

    return {
        "show_all": watch.config.get(
            "show_all", False
        ),
        "modes": [
            {
                "key": "filtre",
                "label": "Seulement ce qui me concerne",
                "description": (
                    "NOVA ne retient que les articles "
                    "qui touchent un fournisseur, une "
                    "maison, un client ou un mot-cle suivi."
                ),
            },
            {
                "key": "tout",
                "label": "Tout ce qui parait",
                "description": (
                    "NOVA rend tout ce que les flux "
                    "publient, ranges par rayon et par date."
                ),
            },
        ],
    }


@router.post("/watch/mode")
def post_mode(payload: ModeSelection):

    watch = MarketWatch()

    saved = watch.set_show_all(
        payload.show_all
    )

    return {
        "success": saved,
        "show_all": watch.config.get(
            "show_all", False
        ),
        "message": (
            "Mode : tout ce qui parait."
            if payload.show_all
            else "Mode : seulement ce qui me concerne."
        ),
    }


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
        "active_sources": [
            entry.get("name", "")
            for entry in watch.active_sources()
        ],
    }
