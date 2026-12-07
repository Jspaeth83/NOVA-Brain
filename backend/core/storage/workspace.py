"""
Point d'entree unique du stockage NOVA.

Tout module qui lit ou ecrit un fichier passe par ici.

La migration est retentee a chaque demarrage tant qu'un temoin
n'a pas ete pose. Elle ne peut donc plus recopier les documents
d'un ancien dossier "vault" a chaque lancement, ce qui rendait
un dossier de donnees vide impossible a obtenir.
"""

from pathlib import Path

from backend.core.storage.app_paths import (
    AppPaths,
)
from backend.core.storage.vault_migration import (
    VaultMigration,
)


class Workspace:

    _instance = None

    _migration_report = None

    def __init__(self):

        self.paths = AppPaths()

        self.paths.initialize()

        self._migrate_once()

    #
    # --------------------------------------------------
    # Instance unique

    @classmethod
    def current(cls) -> "Workspace":

        if cls._instance is None:

            cls._instance = Workspace()

        return cls._instance

    @classmethod
    def reset(cls) -> None:

        cls._instance = None

        cls._migration_report = None

    def _migrate_once(self) -> None:

        if Workspace._migration_report is not None:

            return

        try:

            report = VaultMigration().run()

        except Exception as error:

            report = {
                "message": (
                    "Migration non effectuee : "
                    f"{type(error).__name__}"
                )
            }

        Workspace._migration_report = report

    def migration_report(self) -> dict:

        return Workspace._migration_report or {}

    #
    # --------------------------------------------------
    # Emplacements

    def root(self) -> Path:

        return self.paths.root

    def documents(self) -> Path:

        return self.paths.documents()

    def imports(self) -> Path:

        return self.paths.imports()

    def suppliers(self) -> Path:

        return self.paths.suppliers()

    def mailbox(self) -> Path:

        return self.paths.mailbox()

    def config(self) -> Path:

        return self.paths.config()

    def config_file(self, name: str) -> Path:

        return self.paths.config_file(name)

    def count_documents(self) -> int:

        """
        Nombre de documents metier reellement presents. Sert a
        l'interface : elle doit dire ce que NOVA voit, pas ce
        qu'elle suppose.
        """

        root = self.documents()

        if not root.exists():

            return 0

        supported = (
            ".xlsx",
            ".xlsm",
            ".xls",
            ".csv",
            ".pdf",
            ".docx",
            ".pptx",
            ".txt",
        )

        total = 0

        for path in root.rglob("*"):

            if not path.is_file():

                continue

            if path.suffix.lower() in supported:

                total += 1

        return total

    def describe(self) -> dict:

        return {
            **self.paths.describe(),
            "migration": (
                self.migration_report().get("message", "")
            ),
            "migration_done": (
                VaultMigration().already_done()
            ),
            "documents_count": (
                self.count_documents()
            ),
        }

    #
    # --------------------------------------------------
    # Configurations applicatives

    def read_config(self, name: str, default=None):

        import json

        path = self.config_file(name)

        if not path.exists():

            return default

        try:

            return json.loads(
                path.read_text(encoding="utf-8")
            )

        except Exception:

            return default

    def write_config(self, name: str, content) -> bool:

        import json

        try:

            self.config_file(name).write_text(
                json.dumps(
                    content,
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )

            return True

        except Exception:

            return False
