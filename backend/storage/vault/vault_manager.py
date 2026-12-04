from pathlib import Path

from backend.core.data_paths import (
    data_paths,
)


class VaultManager:

    """
    Gere le dossier de donnees de l'utilisateur.

    L'emplacement est calcule par DataPaths : il ne depend jamais
    du repertoire depuis lequel NOVA est lance. L'ancien code
    utilisait Path("vault"), un chemin relatif, ce qui faisait lire
    ou creer un vault different selon l'endroit de lancement.
    """

    def __init__(self, root=None):

        self.paths = data_paths()

        self.vault_root = (
            Path(root)
            if root is not None
            else self.paths.vault
        )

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
            "Imports",
        ]

        self.vault_root.mkdir(
            parents=True,
            exist_ok=True,
        )

        for folder in folders:

            (
                self.vault_root / folder
            ).mkdir(
                parents=True,
                exist_ok=True,
            )

        return self.get_vault_path()

    def get_vault_path(self):

        return str(
            self.vault_root.resolve()
        )

    def vault_exists(self):

        return self.vault_root.exists()

    def is_empty(self) -> bool:

        """
        Vrai quand aucun document metier n'a encore ete depose.
        La configuration (mail.json, veille.json) ne compte pas :
        un vault avec sa seule configuration reste vierge.
        """

        if not self.vault_root.exists():

            return True

        configuration = {
            "comptes.json",
            "mail.json",
            "veille.json",
            "portefeuille.json",
            "comptes.example.json",
            "mail.example.json",
            "veille.example.json",
            "portefeuille.example.json",
            ".gitkeep",
        }

        structure = {
            "Suppliers",
            "Customers",
            "Pricing",
            "Contracts",
            "Catalogues",
            "IntelligenceCache",
            "Territory",
            "FollowSources",
            "Imports",
        }

        for entry in self.vault_root.iterdir():

            name = entry.name

            if name in configuration:

                continue

            if name in structure:

                continue

            if name == "News":

                continue

            if entry.is_file():

                return False

            if entry.is_dir():

                for child in entry.rglob("*"):

                    if child.is_file():

                        name = child.name

                        if name in configuration:

                            continue

                        return False

        return True

    def report(self) -> dict:

        """
        Etat du vault, tel que l'interface peut l'afficher :
        emplacement reel et vacuite. Sert a prouver au premier
        lancement que NOVA travaille bien sur un dossier neuf.
        """

        return {
            "path": self.get_vault_path(),
            "exists": self.vault_exists(),
            "empty": self.is_empty(),
        }
