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

    def scan_supplier_folder(
        self,
        folder_path: str,
    ):

        folder = Path(folder_path)

        if not folder.exists():

            raise FileNotFoundError(
                f"Dossier introuvable : {folder_path}"
            )

        supplier_name = folder.name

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
                destination / file.name
            )

            shutil.copy2(
                file,
                target_file,
            )

            imported_count += 1

            documents.append(
                {
                    "name": file.name,
                    "path": str(target_file),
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