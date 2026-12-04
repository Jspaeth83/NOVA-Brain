"""
Point d'entree unique du stockage NOVA.

Tout module qui lit ou ecrit un fichier passe par ici. Un seul
endroit a changer le jour ou l'emplacement evolue.

Au premier appel, l'espace de travail est cree et l'ancien dossier
"vault" est migre s'il contient encore des documents.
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

        Workspace._migration_report = (
            report
        )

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

    def describe(self) -> dict:

        return {
            **self.paths.describe(),
            "migration": (
                self.migration_report().get(
                    "message",
                    "",
                )
            ),
        }

    #
    # --------------------------------------------------
    # Configurations applicatives

    def read_config(
        self,
        name: str,
        default=None,
    ):

        import json

        path = self.config_file(name)

        if not path.exists():

            return default

        try:

            return json.loads(
                path.read_text(
                    encoding="utf-8"
                )
            )

        except Exception:

            return default

    def write_config(
        self,
        name: str,
        content,
    ) -> bool:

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
