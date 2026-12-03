from backend.core.memory.sales_ledger import (
    SalesLedger,
)
from backend.intelligence.opportunity_detector import (
    OpportunityDetector,
)


class HomeSalesPayloadBuilder:

    def __init__(self):

        self.detector = (
            OpportunityDetector()
        )

    def build(
        self,
        memory,
    ):

        ledger = SalesLedger()

        ledger.add_many(
            getattr(memory, "sales", [])
        )

        detection = (
            self.detector.detect(
                ledger.transactions
            )
        )

        summary = ledger.summary()

        return {
            "transactions": (
                summary["transactions"]
            ),
            "total_revenue": (
                summary["total_revenue"]
            ),
            "total_commission": (
                summary["total_commission"]
            ),
            "commission_rate": (
                detection["commission_rate"]
            ),
            "client_count": summary["clients"],
            "supplier_count": (
                summary["suppliers"]
            ),
            "period_count": summary["periods"],
            "top_clients": (
                ledger.top_clients(limit=10)
            ),
            "top_suppliers": (
                ledger.top_suppliers(limit=10)
            ),
            "supplier_dependency": (
                detection[
                    "supplier_dependency"
                ]
            ),
            "concentration_client": (
                ledger
                .concentration_client()
            ),
            "revenue_by_period": (
                ledger.revenue_by_period()
            ),
            "opportunities": (
                detection["opportunities"]
            ),
            "risks": detection["risks"],
            "has_dates": (
                summary["periods"] > 0
            ),
        }
