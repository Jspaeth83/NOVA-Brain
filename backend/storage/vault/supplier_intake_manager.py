from pathlib import Path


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

    def scan_supplier_folder(
        self,
        folder_path: str,
    ):

        folder = Path(folder_path)

        if not folder.exists():

            raise FileNotFoundError(
                f"Dossier introuvable : "
                f"{folder_path}"
            )

        documents = []

        for file in folder.rglob("*"):

            if (
                file.is_file()
                and file.suffix.lower()
                in self.SUPPORTED_EXTENSIONS
            ):

                documents.append(
                    {
                        "name": file.name,
                        "path": str(file),
                        "extension": (
                            file.suffix.lower()
                        ),
                        "size": (
                            file.stat().st_size
                        ),
                    }
                )

        return {
            "supplier": folder.name,
            "folder": str(
                folder.resolve()
            ),
            "documents_count": len(
                documents
            ),
            "documents": documents,
        }