"""
Routes /sales et /knowledge : chiffres et etat des connaissances.

La memoire vient du cache partage : ouvrir cet onglet ne relit
plus les documents si rien n'a change.
"""

from fastapi import APIRouter

from backend.core.memory.memory_cache import (
    MemoryCache,
)
from backend.core.sales.sales_analytics import (
    SalesAnalytics,
)
from backend.intelligence.opportunity_detector import (
    OpportunityDetector,
)

router = APIRouter()


@router.get("/sales")
def get_sales():

    return SalesAnalytics().analyze(
        MemoryCache.memory()
    )


@router.get("/sales/opportunities")
def get_opportunities():

    memory = MemoryCache.memory()

    return OpportunityDetector().detect(
        getattr(memory, "sales", [])
    )


@router.get("/knowledge")
def get_knowledge():

    memory = MemoryCache.memory()

    builder = MemoryCache.last_builder()

    return {
        "suppliers": len(memory.suppliers),
        "clients": len(memory.clients),
        "products": len(memory.products),
        "sales": len(
            getattr(memory, "sales", [])
        ),
        "revenue": memory.total_revenue,
        "commission": memory.total_commission,
        "documents": MemoryCache.state()[
            "documents"
        ],
        "documents_read": len(
            getattr(builder, "documents_read", [])
        ),
        "aliases_declared": getattr(
            builder, "aliases_declared", 0
        ),
        "reference_sheet": getattr(
            builder, "reference_sheet", ""
        ),
    }
