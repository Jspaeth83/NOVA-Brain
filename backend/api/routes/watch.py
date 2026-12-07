"""
Routes /watch : veille informative et sectorielle.

    GET  /watch              les signaux du moment
    GET  /watch/sectors      le catalogue des rayons disponibles
    POST /watch/sectors      enregistre les rayons de l'utilisateur
    GET  /watch/mode         filtre ou tout afficher
    POST /watch/mode         change le mode de lecture
    GET  /watch/config       la configuration active

La memoire vient du cache partage : les fournisseurs, maisons et
clients ne sont plus relus depuis les documents a chaque appel.
"""

from typing import List
from typing import Optional

from fastapi import APIRouter
from pydantic import BaseModel

from backend.core.memory.memory_cache import (
    MemoryCache,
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


def _context():

    memory = MemoryCache.memory()

    return {
        "suppliers": [
            item.get("name", "")
            for item in memory.suppliers
        ],
        "houses": sorted(
            {
                item.get("house") or ""
                for item in memory.products
                if item.get("house")
            }
        ),
        "clients": [
            item.get("name", "")
            for item in memory.clients
        ],
    }


@router.get("/watch")
def get_watch(show_all: Optional[bool] = None):

    context = _context()

    result = MarketWatch().collect(
        suppliers=context["suppliers"],
        houses=context["houses"],
        clients=context["clients"],
        show_all=show_all,
    )

    result["suppliers_checked"] = len(
        context["suppliers"]
    )

    result["houses_checked"] = len(
        context["houses"]
    )

    result["clients_checked"] = len(
        context["clients"]
    )

    return result


@router.get("/watch/sectors")
def get_sectors():

    watch = MarketWatch()

    watch.neutralize()

    persisted = watch.persisted()

    return {
        "catalog": SectorCatalog.catalog(),
        "selected": persisted.get("sectors", []),
        "show_all": persisted.get("show_all", False),
    }


@router.post("/watch/sectors")
def post_sectors(payload: SectorSelection):

    watch = MarketWatch()

    saved = watch.set_sectors(payload.sectors)

    ignored = [
        key
        for key in payload.sectors
        if SectorCatalog.get(key) is None
    ]

    persisted = watch.persisted()

    return {
        "success": saved,
        "selected": persisted.get("sectors", []),
        "ignored": ignored,
        "source_count": len(
            watch.active_sources()
        ),
        "config_path": str(
            watch.workspace.config_file(
                watch.CONFIG_NAME
            )
        ),
        "error": watch.last_error,
        "message": (
            f"{len(persisted.get('sectors', []))} "
            "rayon(s) enregistre(s)."
            if saved
            else "Enregistrement impossible."
        ),
    }


@router.get("/watch/mode")
def get_mode():

    watch = MarketWatch()

    watch.neutralize()

    return {
        "show_all": watch.persisted().get(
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

    persisted = watch.persisted()

    return {
        "success": saved,
        "show_all": persisted.get(
            "show_all", False
        ),
        "error": watch.last_error,
        "message": (
            "Mode : tout ce qui parait."
            if payload.show_all
            else "Mode : seulement ce qui me concerne."
        ),
    }


@router.get("/watch/config")
def get_watch_config():

    watch = MarketWatch()

    watch.neutralize()

    persisted = watch.persisted()

    return {
        "config_path": str(
            watch.workspace.config_file(
                watch.CONFIG_NAME
            )
        ),
        "exists": True,
        "active": watch.config,
        "persisted": persisted,
        "active_sources": [
            entry.get("name", "")
            for entry in watch.active_sources()
        ],
        "keywords_are_neutral": all(
            word in MarketWatch.NEUTRAL_KEYWORDS
            or word in MarketWatch.EXTRA_KEYWORDS
            for word in persisted.get(
                "keywords", []
            )
        ),
    }
