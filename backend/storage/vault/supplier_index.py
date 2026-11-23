from backend.storage.vault.supplier_card_registry import (
    SupplierCardRegistry,
)


class SupplierIndex:

    def __init__(self):

        self.registry = (
            SupplierCardRegistry()
        )

    def get_supplier_names(self):

        cards = (
            self.registry.get_all_cards()
        )

        return sorted(
            cards.keys()
        )

    def count_suppliers(self):

        return len(
            self.get_supplier_names()
        )