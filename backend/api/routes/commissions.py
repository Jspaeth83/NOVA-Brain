"""
Routes /commissions : suivi de l'encaissement des commissions.

Repond a la question du 1er du mois : qu'est-ce qui est regle,
qu'est-ce qui reste a percevoir.
"""

from fastapi import APIRouter

from backend.core.memory.universal_memory_builder_v3 import (
    UniversalMemoryBuilderV3,
)
from backend.core.sales.commission_tracker import (
    CommissionTracker,
)

router = APIRouter()

VAULT_PATH = "vault"


def _workbook_path() -> str:

    from pathlib import Path

    vault = Path(VAULT_PATH)

    if not vault.exists():
        return ""

    for path in sorted(
        vault.rglob("*.xlsx")
    ):

        return str(path)

    return ""


@router.get("/commissions")
def get_commissions():

    builder = UniversalMemoryBuilderV3(
        VAULT_PATH
    )

    memory = builder.build()

    tracker = CommissionTracker()

    result = tracker.analyze(
        getattr(memory, "sales", []),
        _workbook_path(),
    )

    result["reference_sheet"] = (
        builder.reference_sheet
    )

    return result
