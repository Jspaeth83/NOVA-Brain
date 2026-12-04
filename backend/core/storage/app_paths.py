"""
Emplacement des donnees de NOVA.

L'utilisateur ne doit JAMAIS manipuler un dossier interne. NOVA
range donc ses donnees dans le dossier applicatif de la session :

    Windows : %APPDATA%\\NOVA
    macOS   : ~/Library/Application Support/NOVA
    Linux   : ~/.local/share/NOVA

Un emplacement peut etre force par la variable d'environnement
NOVA_DATA_DIR, utile pour les tests.

L'application y cree elle-meme ce dont elle a besoin : documents
importes, configuration, exports de boite. L'utilisateur passe
uniquement par l'interface.
"""

import os
import sys
from pathlib import Path
from typing import List


class AppPaths:

    APP_NAME = "NOVA"

    FOLDERS = (
        "documents",
        "documents/imports",
        "documents/suppliers",
        "mailbox",
        "config",
        "logs",
    )

    def __init__(self):

        self.root = self._root()

    def _root(self) -> Path:

        forced = os.environ.get(
            "NOVA_DATA_DIR"
        )

        if forced:

            return Path(forced).expanduser()

        if sys.platform.startswith("win"):

            base = os.environ.get(
                "APPDATA"
            )

            if base:

                return Path(base) / self.APP_NAME

            return (
                Path.home()
                / "AppData"
                / "Roaming"
                / self.APP_NAME
            )

        if sys.platform == "darwin":

            return (
                Path.home()
                / "Library"
                / "Application Support"
                / self.APP_NAME
            )

        return (
            Path.home()
            / ".local"
            / "share"
            / self.APP_NAME
        )

    def initialize(self) -> Path:

        self.root.mkdir(
            parents=True,
            exist_ok=True,
        )

        for folder in self.FOLDERS:

            (
                self.root / folder
            ).mkdir(
                parents=True,
                exist_ok=True,
            )

        return self.root

    #
    # --------------------------------------------------
    # Chemins nommes

    def documents(self) -> Path:

        return self.root / "documents"

    def imports(self) -> Path:

        return (
            self.root
            / "documents"
            / "imports"
        )

    def suppliers(self) -> Path:

        return (
            self.root
            / "documents"
            / "suppliers"
        )

    def mailbox(self) -> Path:

        return self.root / "mailbox"

    def config(self) -> Path:

        return self.root / "config"

    def config_file(
        self,
        name: str,
    ) -> Path:

        return self.config() / name

    def logs(self) -> Path:

        return self.root / "logs"

    def exists(self) -> bool:

        return self.root.exists()

    def describe(self) -> dict:

        return {
            "root": str(self.root),
            "documents": str(
                self.documents()
            ),
            "mailbox": str(
                self.mailbox()
            ),
            "config": str(
                self.config()
            ),
            "exists": self.exists(),
        }
