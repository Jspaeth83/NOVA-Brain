"""
Routes /commissions : suivi de l'encaissement des commissions.

La memoire vient du cache partage.
"""

from fastapi import APIRouter

from backend.core.memory.memory_cache import (
    MemoryCache,
)
from backend.core.sales.commission_tracker import (
    CommissionTracker,
)
from backend.core.storage.workspace import (
    Workspace,
)

router = APIRouter()


def _workbook_path() -> str:

    documents = Workspace.current().documents()

    if not documents.exists():

        return ""

    for path in sorted(documents.rglob("*.xlsx")):

        return str(path)

    return ""


@router.get("/commissions")
def get_commissions():

    memory = MemoryCache.memory()

    builder = MemoryCache.last_builder()

    result = CommissionTracker().analyze(
        getattr(memory, "sales", []),
        _workbook_path(),
    )

    result["reference_sheet"] = getattr(
        builder, "reference_sheet", ""
    )

    return result
