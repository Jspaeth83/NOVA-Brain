from fastapi import APIRouter

from backend.core.memory.universal_memory_builder_v3 import (
    UniversalMemoryBuilderV3,
)
from backend.core.sales.sales_analytics import (
    SalesAnalytics,
)
from backend.intelligence.opportunity_detector import (
    OpportunityDetector,
)

router = APIRouter()

VAULT_PATH = "vault"


def _build_memory():

    return (
        UniversalMemoryBuilderV3(
            VAULT_PATH
        ).build()
    )


@router.get("/sales")
def get_sales():

    return (
        SalesAnalytics().analyze(
            _build_memory()
        )
    )


@router.get("/sales/opportunities")
def get_opportunities():

    memory = _build_memory()

    return (
        OpportunityDetector().detect(
            getattr(memory, "sales", [])
        )
    )


@router.get("/knowledge")
def get_knowledge():

    memory = _build_memory()

    return {
        "suppliers": len(memory.suppliers),
        "clients": len(memory.clients),
        "products": len(memory.products),
        "documents": 0,
        "offers": 0,
        "contacts": 0,
        "sales": len(
            getattr(memory, "sales", [])
        ),
        "revenue": memory.total_revenue,
        "commission": (
            memory.total_commission
        ),
    }
