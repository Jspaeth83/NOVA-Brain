from pathlib import Path


class DocumentManager:

    def get_documents(
        self,
        supplier_path: Path,
    ):

        documents = []

        for file in supplier_path.rglob("*"):

            if file.is_file():

                documents.append(
                    {
                        "name": file.name,
                        "path": str(file),
                        "extension": file.suffix.lower(),
                        "size": file.stat().st_size,
                    }
                )

        return sorted(
            documents,
            key=lambda x: x["name"],
        )