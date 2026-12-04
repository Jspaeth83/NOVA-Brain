"""
Migration des donnees existantes.

Les premieres versions rangeaient les documents dans un dossier
"vault" visible, a cote du code. Les nouvelles rangent tout dans
le dossier applicatif de l'utilisateur.

CE QUI AVAIT ETE FAIT FAUX :

le chemin par defaut etait "vault", un chemin RELATIF. Resolu
depuis le repertoire courant, il designait le dossier du projet
quand on lancait NOVA depuis la racine, et rien du tout ailleurs.
Pire : le dossier applicatif restait vide tant que rien n'y avait
ete importe, donc la migration se declenchait a CHAQUE demarrage
et recopiait les documents du projet en silence. Vider son dossier
de donnees et relancer NOVA suffisait a tout voir revenir.

CE QUI CHANGE :

1. L'ancien dossier est cherche a un emplacement ABSOLU, deduit de
   la position du code, jamais du repertoire courant.
2. La migration ne s'execute qu'une fois : un temoin est pose dans
   la configuration.
3. Un utilisateur peut la forcer (force=True) ou l'ignorer
   (NOVA_SKIP_MIGRATION=1).
4. Tout est consigne dans config/migration.json.

Aucun document n'est perdu, aucun n'est invente.
"""

import json
import os
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any
from typing import Dict

from backend.core.storage.app_paths import (
    AppPaths,
)


class VaultMigration:

    REPORT_NAME = "migration.json"

    MARKER_NAME = "migration.done"

    ENV_SKIP = "NOVA_SKIP_MIGRATION"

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

    def __init__(self, legacy_path=None):

        self.paths = AppPaths()

        self.legacy = (
            Path(legacy_path)
            if legacy_path is not None
            else self._project_vault()
        )

    def _project_vault(self) -> Path:

        """
        Ancien dossier "vault", cherche a cote du code source et
        non dans le repertoire courant : on remonte depuis ce
        fichier jusqu'a un dossier contenant backend/.
        """

        here = Path(__file__).resolve()

        for parent in here.parents:

            if not (parent / "backend").is_dir():

                continue

            candidate = parent / "vault"

            if candidate.is_dir():

                return candidate

        return here.parent / "vault"

    def marker(self) -> Path:

        return self.paths.config_file(
            self.MARKER_NAME
        )

    def already_done(self) -> bool:

        return self.marker().exists()

    def needed(self) -> bool:

        if os.environ.get(self.ENV_SKIP):

            return False

        if self.already_done():

            return False

        if not self.legacy.exists():

            return False

        if not self._has_documents(self.legacy):

            return False

        target = self.paths.documents()

        if not target.exists():

            return True

        return not self._has_documents(target)

    def _has_documents(self, root: Path) -> bool:

        if not root.exists():

            return False

        for path in root.rglob("*"):

            if not path.is_file():

                continue

            if path.name in (
                self.REPORT_NAME,
                self.MARKER_NAME,
            ):

                continue

            if path.suffix.lower() in self.SUPPORTED:

                return True

        return False

    def run(self, force: bool = False) -> Dict[str, Any]:

        self.paths.initialize()

        report: Dict[str, Any] = {
            "date": datetime.now().isoformat(
                timespec="seconds"
            ),
            "legacy": str(self.legacy),
            "target": str(self.paths.documents()),
            "needed": self.needed(),
            "migrated": [],
            "skipped": [],
            "errors": [],
        }

        if os.environ.get(self.ENV_SKIP) and not force:

            report["message"] = (
                "Migration desactivee par "
                f"{self.ENV_SKIP}."
            )

            return report

        if self.already_done() and not force:

            report["message"] = (
                "Migration deja effectuee le "
                f"{self._marker_date()}."
            )

            return report

        if not self.needed() and not force:

            report["message"] = (
                "Aucune migration necessaire."
            )

            self._mark_done(report)

            return report

        if not self.legacy.exists():

            report["message"] = (
                "Aucun ancien dossier a migrer."
            )

            self._mark_done(report)

            return report

        for path in sorted(self.legacy.rglob("*")):

            if not path.is_file():

                continue

            extension = path.suffix.lower()

            if extension not in self.SUPPORTED:

                report["skipped"].append(path.name)

                continue

            if path.name in (
                self.REPORT_NAME,
                self.MARKER_NAME,
            ):

                continue

            relative = path.relative_to(self.legacy)

            target = self._target_for(relative, extension)

            if target is None:

                report["skipped"].append(path.name)

                continue

            target.parent.mkdir(
                parents=True,
                exist_ok=True,
            )

            if target.exists():

                report["skipped"].append(path.name)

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
            f"{len(report['migrated'])} fichier(s) "
            "migre(s), "
            f"{len(report['skipped'])} deja "
            "present(s), "
            f"{len(report['errors'])} erreur(s)."
        )

        self._write_report(report)

        self._mark_done(report)

        return report

    def _target_for(self, relative: Path, extension: str):

        parts = list(relative.parts)

        lowered = [part.lower() for part in parts]

        if extension in (".mbox", ".eml"):

            return self.paths.mailbox() / relative.name

        if extension == ".json":

            return (
                self.paths.config()
                / relative.name
            )

        roots = (
            "suppliers",
            "fournisseurs",
            "imports",
            "documents",
        )

        for index, part in enumerate(lowered):

            if part not in roots:

                continue

            rest = parts[index + 1 :]

            if not rest:

                return None

            folder = (
                "suppliers"
                if part in (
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

        return (
            self.paths.documents()
            / "imports"
            / relative.name
        )

    def _mark_done(self, report: Dict[str, Any]) -> None:

        try:

            self.marker().write_text(
                json.dumps(
                    {
                        "date": datetime.now().isoformat(
                            timespec="seconds"
                        ),
                        "migrated": len(
                            report.get("migrated", [])
                        ),
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )

        except Exception:

            pass

    def _marker_date(self) -> str:

        try:

            content = json.loads(
                self.marker().read_text(
                    encoding="utf-8"
                )
            )

            return str(content.get("date", ""))

        except Exception:

            return ""

    def _write_report(self, report: Dict[str, Any]) -> None:

        try:

            self.paths.config_file(
                self.REPORT_NAME
            ).write_text(
                json.dumps(
                    report,
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )

        except Exception:

            pass

    def last_report(self) -> Dict[str, Any]:

        path = self.paths.config_file(
            self.REPORT_NAME
        )

        if not path.exists():

            return {}

        try:

            return json.loads(
                path.read_text(encoding="utf-8")
            )

        except Exception:

            return {}
