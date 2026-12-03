from fastapi import APIRouter

from backend.core.memory.sales_ledger import (
    SalesLedger,
)
from backend.core.memory.universal_memory_builder_v3 import (
    UniversalMemoryBuilderV3,
)

router = APIRouter()

VAULT_PATH = "vault"


@router.get("/suppliers")
def get_suppliers():

    memory = (
        UniversalMemoryBuilderV3(
            VAULT_PATH
        ).build()
    )

    ledger = SalesLedger()

    ledger.add_many(
        getattr(memory, "sales", [])
    )

    revenue = (
        ledger.revenue_by_supplier()
    )

    commission = (
        ledger.commission_by_supplier()
    )

    total = ledger.total_revenue()

    suppliers = []

    for supplier in memory.suppliers:

        name = supplier.get("name", "")

        supplier_revenue = revenue.get(
            name,
            0.0,
        )

        suppliers.append(
            {
                "name": name,
                "revenue": supplier_revenue,
                "commission": (
                    commission.get(name, 0.0)
                ),
                "share": (
                    round(
                        supplier_revenue
                        / total
                        * 100,
                        2,
                    )
                    if total > 0
                    else 0.0
                ),
                "documents": 0,
                "products": sum(
                    1
                    for product in (
                        memory.products
                    )
                    if product.get("supplier")
                    == name
                ),
                "offers": 0,
                "contacts": 0,
            }
        )

    suppliers.sort(
        key=lambda item: item["revenue"],
        reverse=True,
    )

    return suppliers
