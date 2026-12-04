"""
Migration des donnees existantes.

Les premieres versions rangeaient les documents dans un dossier
"vault" visible, a cote du code. Les nouvelles versions rangent
tout dans le dossier applicatif de l'utilisateur.

Ce module fait le transfert UNE SEULE FOIS, au premier lancement :

    - si le dossier applicatif contient deja des documents, on ne
touche a rien ;
    - sinon, tout ce qui est dans "vault" est copie dans
      l'espace applicatif, structure conservee ;
    - la copie n'efface RIEN de l'original : en cas de doute,
      l'utilisateur garde ses fichiers ;
    - un compte rendu est ecrit dans le dossier de configuration,
      pour savoir ce qui a ete migre et quand.

Aucun document n'est perdu, aucun n'est invente.
"""

import json
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any
from typing import Dict
from typing import List

from backend.core.storage.app_paths import (
    AppPaths,
)


class VaultMigration:

    REPORT_NAME = "migration.json"

    SUPPORTED = (
        ".xlsx",
        ".xlsm",
        ".xls",
        ".csv",
        ".pdf",
        ".docx",
        ".pptx",
        ".txt",
        ".msg",
        ".eml",
        ".mbox",
        ".json",
    )

    def __init__(
        self,
        legacy_path: str = "vault",
    ):

        self.paths = AppPaths()

        self.legacy = Path(legacy_path)

    #
    # --------------------------------------------------
    # Etat

    def needed(self) -> bool:

        if not self.legacy.exists():

            return False

        if not self._has_documents(
            self.legacy
        ):

            return False

        target = self.paths.documents()

        if not target.exists():

            return True

        return not self._has_documents(
            target
        )

    def _has_documents(
        self,
        root: Path,
    ) -> bool:

        if not root.exists():

            return False

        for path in root.rglob("*"):

            if not path.is_file():
                continue

            if path.suffix.lower() in (
                self.SUPPORTED
            ):
                return True

        return False

    #
    # --------------------------------------------------
    # Migration

    def run(
        self,
        force: bool = False,
    ) -> Dict[str, Any]:

        self.paths.initialize()

        report: Dict[str, Any] = {
            "date": datetime.now().isoformat(
                timespec="seconds"
            ),
            "legacy": str(self.legacy),
            "target": str(
                self.paths.documents()
            ),
            "needed": self.needed(),
            "migrated": [],
            "skipped": [],
            "errors": [],
        }

        if not self.needed() and not force:

            report["message"] = (
                "Aucune migration necessaire."
            )

            return report

        if not self.legacy.exists():

            report["message"] = (
                "Aucun ancien dossier a "
                "migrer."
            )

            return report

        for path in sorted(
            self.legacy.rglob("*")
        ):

            if not path.is_file():
                continue

            extension = path.suffix.lower()

            if extension not in self.SUPPORTED:

                report["skipped"].append(
                    path.name
                )

                continue

            relative = path.relative_to(
                self.legacy
            )

            target = self._target_for(
                relative,
                extension,
            )

            if target is None:

                report["skipped"].append(
                    path.name
                )

                continue

            target.parent.mkdir(
                parents=True,
                exist_ok=True,
            )

            if target.exists():

                report["skipped"].append(
                    path.name
                )

                continue

            try:

                shutil.copy2(path, target)

                report["migrated"].append(
                    {
                        "name": path.name,
                        "from": str(relative),
                        "to": str(
                            target.relative_to(
                                self.paths.root
                            )
                        ),
                    }
                )

            except Exception as error:

                report["errors"].append(
                    f"{path.name} : "
                    f"{type(error).__name__}"
                )

        report["message"] = (
            f"{len(report['migrated'])} "
            "fichier(s) migre(s), "
            f"{len(report['skipped'])} "
            "deja present(s), "
            f"{len(report['errors'])} "
            "erreur(s)."
        )

        self._write_report(report)

        return report

    def _target_for(
        self,
        relative: Path,
        extension: str,
    ) -> Path | None:

        parts = list(relative.parts)

        lowered = [
            part.lower() for part in parts
        ]

        #
        # Les exports de boite vont dans mailbox.
        #

        if extension in (
            ".mbox",
            ".eml",
        ):

            return (
                self.paths.mailbox()
                / relative.name
            )

        #
        # Les fichiers de configuration vont dans config.
        #

        if extension == ".json":

            return (
                self.paths.config()
                / relative.name
            )

        #
        # Les documents d'un fournisseur gardent leur
        # arborescence sous suppliers.
        #

        roots = (
            "suppliers",
            "fournisseurs",
            "imports",
            "documents",
        )

        for index, part in enumerate(
            lowered
        ):

            if part not in roots:
                continue

            rest = parts[index + 1 :]

            if not rest:
                return None

            folder = (
                "suppliers"
                if part
                in (
                    "suppliers",
                    "fournisseurs",
                )
                else "imports"
            )

            return (
                self.paths.documents()
                / folder
                / Path(*rest)
            )

        #
        # Sinon : imports.
        #

        return (
            self.paths.documents()
            / "imports"
            / relative.name
        )

    def _write_report(
        self,
        report: Dict[str, Any],
    ) -> None:

        try:

            path = self.paths.config_file(
                self.REPORT_NAME
            )

            path.write_text(
                json.dumps(
                    report,
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )

        except Exception:

            pass

    def last_report(
        self,
    ) -> Dict[str, Any]:

        path = self.paths.config_file(
            self.REPORT_NAME
        )

        if not path.exists():

            return {}

        try:

            return json.loads(
                path.read_text(
                    encoding="utf-8"
                )
            )

        except Exception:

            return {}
