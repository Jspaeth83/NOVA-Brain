"""
Import d'un fichier choisi par l'utilisateur.

L'interface ouvre la boite de dialogue du systeme (Tauri, ou le
navigateur a defaut) et transmet le CHEMIN du fichier. Le backend le
copie dans son propre espace de travail.

L'utilisateur ne voit jamais ou le fichier est range : il choisit,
l'application dispose.
"""

import shutil
from pathlib import Path
from typing import Any
from typing import Dict

from backend.core.storage.app_paths import (
    AppPaths,
)


class FileIntake:

    MAIL_EXTENSIONS = (
        ".mbox",
        ".eml",
        ".txt",
    )

    DOCUMENT_EXTENSIONS = (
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
    )

    def __init__(self):

        self.paths = AppPaths()

        self.paths.initialize()

    def _destination(
        self,
        kind: str,
    ) -> Path:

        if kind == "mailbox":

            return self.paths.mailbox()

        if kind == "supplier":

            return self.paths.suppliers()

        return self.paths.imports()

    def accept(
        self,
        source_path: str,
        kind: str = "document",
        subfolder: str = "",
    ) -> Dict[str, Any]:

        source = Path(
            str(source_path)
        ).expanduser()

        if not source.exists():

            return {
                "success": False,
                "message": (
                    "Fichier introuvable : "
                    "le chemin transmis "
                    "n'existe pas."
                ),
            }

        if not source.is_file():

            return self.accept_folder(
                source,
                kind,
            )

        extension = source.suffix.lower()

        allowed = (
            self.MAIL_EXTENSIONS
            if kind == "mailbox"
            else self.DOCUMENT_EXTENSIONS
        )

        if extension not in allowed:

            return {
                "success": False,
                "message": (
                    "Type non pris en charge : "
                    f"{extension}"
                ),
            }

        destination = self._destination(kind)

        if subfolder:

            safe = "".join(
                c
                for c in str(subfolder)
                if c.isalnum()
                or c in " -_."
            ).strip()

            if safe:

                destination = (
                    destination / safe
                )

        destination.mkdir(
            parents=True,
            exist_ok=True,
        )

        target = destination / source.name

        try:

            shutil.copy2(
                source,
                target,
            )

        except Exception as error:

            return {
                "success": False,
                "message": (
                    "Copie impossible : "
                    f"{type(error).__name__}"
                ),
            }

        return {
            "success": True,
            "name": source.name,
            "extension": extension,
            "size": target.stat().st_size,
            "kind": kind,
            "message": (
                f"{source.name} a ete "
                "integre a NOVA."
            ),
        }

    def accept_folder(
        self,
        source: Path,
        kind: str = "document",
    ) -> Dict[str, Any]:

        if not source.is_dir():

            return {
                "success": False,
                "message": (
                    "Chemin invalide."
                ),
            }

        destination = self._destination(
            kind
        ) / source.name

        imported = 0

        try:

            for path in source.rglob("*"):

                if not path.is_file():
                    continue

                if path.suffix.lower() not in (
                    self.DOCUMENT_EXTENSIONS
                ):
                    continue

                relative = path.relative_to(
                    source
                )

                target = destination / relative

                target.parent.mkdir(
                    parents=True,
                    exist_ok=True,
                )

                shutil.copy2(
                    path,
                    target,
                )

                imported += 1

        except Exception as error:

            return {
                "success": False,
                "message": (
                    "Copie impossible : "
                    f"{type(error).__name__}"
                ),
            }

        return {
            "success": True,
            "name": source.name,
            "kind": kind,
            "imported": imported,
            "message": (
                f"{imported} fichier(s) "
                "integres a NOVA."
            ),
        }
