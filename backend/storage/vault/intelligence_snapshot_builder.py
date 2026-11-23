from backend.storage.vault.supplier_intelligence_snapshot import (
    SupplierIntelligenceSnapshot,
)


class IntelligenceSnapshotBuilder:

    def __init__(self):

        self.snapshot = (
            SupplierIntelligenceSnapshot()
        )

    def build(
        self,
        supplier_snapshot,
        domain_snapshot,
        price_snapshot,
    ):

        return self.snapshot.build(
            supplier_snapshot,
            domain_snapshot,
            price_snapshot,
        )