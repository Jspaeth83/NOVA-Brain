from pathlib import Path


class VaultManager:

    def __init__(self):
        self.vault_root = Path("vault")

    def initialize(self):

        folders = [
            "Suppliers",
            "Customers",
            "Pricing",
            "Contracts",
            "Catalogues",
            "IntelligenceCache",
            "Territory",
            "FollowSources",
        ]

        self.vault_root.mkdir(
            exist_ok=True
        )

        for folder in folders:

            (
                self.vault_root / folder
            ).mkdir(
                parents=True,
                exist_ok=True,
            )

    def get_vault_path(self):

        return str(
            self.vault_root.resolve()
        )

    def vault_exists(self):

        return (
            self.vault_root.exists()
        )