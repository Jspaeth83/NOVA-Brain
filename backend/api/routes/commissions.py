"""
Routes /commissions : suivi de l'encaissement des commissions.
"""

from fastapi import APIRouter

from backend.core.memory.universal_memory_builder_v3 import (
    UniversalMemoryBuilderV3,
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

    builder = UniversalMemoryBuilderV3()

    memory = builder.build()

    result = CommissionTracker().analyze(
        getattr(memory, "sales", []),
        _workbook_path(),
    )

    result["reference_sheet"] = (
        builder.reference_sheet
    )

    return result
