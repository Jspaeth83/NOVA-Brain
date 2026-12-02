from pathlib import Path
import shutil

from backend.storage.vault.vault_manager import (
    VaultManager,
)


class SupplierIntakeManager:

    SUPPORTED_EXTENSIONS = {
        ".pdf",
        ".xlsx",
        ".xls",
        ".docx",
        ".pptx",
        ".csv",
        ".msg",
        ".eml",
        ".txt",
    }

    def __init__(self):
        self.vault = VaultManager()
        self.vault.initialize()

        self.imports_path = (
            Path(
                self.vault.get_vault_path()
            )
            / "Imports"
        )

        self.imports_path.mkdir(
            parents=True,
            exist_ok=True,
        )

    def scan_supplier_folder(
        self,
        path: str,
    ):

        source = Path(path)

        if not source.exists():
            raise FileNotFoundError(
                f"Chemin introuvable : {path}"
            )

        if source.is_file():
            return self._import_single_file(
                source
            )

        return self._import_folder(
            source
        )

    def _import_single_file(
        self,
        file: Path,
    ):

        if (
            file.suffix.lower()
            not in self.SUPPORTED_EXTENSIONS
        ):
            raise ValueError(
                f"Type non supporté : {file.suffix}"
            )

        destination = (
            self.imports_path
            / file.name
        )

        shutil.copy2(
            file,
            destination,
        )

        documents = [
            {
                "name": file.name,
                "path": str(destination),
                "extension": file.suffix.lower(),
                "size": file.stat().st_size,
            }
        ]

        return {
            "supplier": "Import Manuel",
            "folder": str(
                self.imports_path
            ),
            "documents_count": 1,
            "imported_count": 1,
            "documents": documents,
        }

    def _import_folder(
        self,
        folder: Path,
    ):

        supplier_name = (
            folder.name
        )

        destination = (
            Path(
                self.vault.get_vault_path()
            )
            / "Suppliers"
            / supplier_name
        )

        destination.mkdir(
            parents=True,
            exist_ok=True,
        )

        documents = []
        imported_count = 0

        for file in folder.rglob("*"):

            if (
                not file.is_file()
                or file.suffix.lower()
                not in self.SUPPORTED_EXTENSIONS
            ):
                continue

            target_file = (
                destination
                / file.name
            )

            shutil.copy2(
                file,
                target_file,
            )

            imported_count += 1

            documents.append(
                {
                    "name": file.name,
                    "path": str(
                        target_file
                    ),
                    "extension": (
                        file.suffix.lower()
                    ),
                    "size": (
                        file.stat().st_size
                    ),
                }
            )

        return {
            "supplier": supplier_name,
            "folder": str(
                destination
            ),
            "documents_count": len(
                documents
            ),
            "imported_count": imported_count,
            "documents": documents,
        }