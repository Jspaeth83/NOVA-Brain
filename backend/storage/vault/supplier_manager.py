from pathlib import Path

from backend.storage.vault.vault_manager import (
    VaultManager,
)


class SupplierManager:

    def __init__(self):

        self.vault = VaultManager()

        self.vault.initialize()

        self.suppliers_root = (
            Path("vault")
            / "Suppliers"
        )

    def create_supplier(
        self,
        supplier_name: str,
    ):

        supplier_path = (
            self.suppliers_root
            / supplier_name
        )

        supplier_path.mkdir(
            parents=True,
            exist_ok=True,
        )

        folders = [
            "Catalogues",
            "Pricing",
            "Promotions",
            "Contracts",
            "Emails",
            "News",
            "Attachments",
        ]

        for folder in folders:

            (
                supplier_path / folder
            ).mkdir(
                parents=True,
                exist_ok=True,
            )

        return supplier_path

    def supplier_exists(
        self,
        supplier_name: str,
    ):

        return (
            self.suppliers_root
            / supplier_name
        ).exists()

    def list_suppliers(self):

        if not self.suppliers_root.exists():

            return []

        return sorted(
            [
                item.name
                for item in self.suppliers_root.iterdir()
                if item.is_dir()
            ]
        )