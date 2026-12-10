"""
Routes /sales, /profitability et /knowledge.

LES CHIFFRES FINANCIERS DU CENTRE VIENNENT DU CLASSEUR DE PILOTAGE :

quand un classeur de pilotage est present parmi les documents, les
lignes de vente, le CA, les commissions et le reste a percevoir
sont ceux de budget_reader — verifies contre le classeur : 238
lignes, 243 079,83 de CA, 18 224,54 de commissions, 2 191,35 de
reste a percevoir. La memoire generale reste la source des
fournisseurs, clients et produits.

Sans classeur de pilotage, rien ne change : la memoire generale
fournit tout, comme avant. Le champ financial_source dit d'ou
viennent les chiffres affiches, financial_reading dit si la
premiere lecture du classeur est encore en cours.
"""

from fastapi import APIRouter

from backend.core.memory.budget_source import (
    pilotage,
    pilotage_nowait,
)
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


@router.get("/profitability")
def get_profitability():

    """Le taux reel de commission par fournisseur."""

    data = pilotage()

    if data is None:

        return {"source": "", "suppliers": []}

    return {
        "source": data["name"],
        "suppliers": data.get("profitability", []),
    }


@router.get("/knowledge")
def get_knowledge():

    memory = MemoryCache.memory()

    builder = MemoryCache.last_builder()

    result = {
        "suppliers": len(memory.suppliers),
        "clients": len(memory.clients),
        "products": len(memory.products),
        "sales": len(
            getattr(memory, "sales", [])
        ),
        "revenue": memory.total_revenue,
        "commission": memory.total_commission,
        "commission_paid": 0.0,
        "commission_unpaid": 0.0,
        "financial_source": "memoire",
        "financial_reading": False,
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

    try:

        state = pilotage_nowait()

    except Exception:

        state = {"data": None, "reading": False}

    data = state["data"]

    result["financial_reading"] = state["reading"]

    if data:

        result.update(
            {
                "sales": data["count"],
                "revenue": data["revenue"],
                "commission": data["commission"],
                "commission_paid": data.get("paid", 0.0),
                "commission_unpaid": data.get("unpaid", 0.0),
                "financial_source": data["name"],
                "reference_sheet": data.get("sheet", ""),
            }
        )

    return result
