from pathlib import Path

from backend.core.storage.workspace import (
    Workspace,
)


class VaultManager:

    """
    Gere le dossier de donnees de l'utilisateur.

    L'emplacement vient de Workspace, donc de AppPaths : il est
    calcule depuis la session utilisateur et ne depend jamais du
    repertoire depuis lequel NOVA est lance.

    L'ancien code utilisait Path("vault"), un chemin relatif. NOVA
    lisait donc le dossier "vault" du projet quand on le lancait
    depuis la racine, un autre quand on le lancait depuis frontend.
    C'est cette faute qui faisait croire a un vault non vide.
    """

    def __init__(self, root=None):

        self.workspace = Workspace.current()

        self.vault_root = (
            Path(root)
            if root is not None
            else self.workspace.root()
        )

    def initialize(self):

        """
        Cree l'arborescence attendue par le moteur. AppPaths cree
        deja documents/ config/ logs/ mailbox/ ; on ajoute ici les
        dossiers metier, sous documents/, pour ne pas melanger les
        documents importes et la configuration.
        """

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

        for folder in folders:

            (
                self.vault_root / folder
            ).mkdir(
                parents=True,
                exist_ok=True,
            )

        return self.get_vault_path()

    def get_vault_path(self):

        return str(self.vault_root.resolve())

    def vault_exists(self):

        return self.vault_root.exists()

    def report(self) -> dict:

        return {
            "path": self.get_vault_path(),
            "exists": self.vault_exists(),
            "storage": self.workspace.describe(),
        }
