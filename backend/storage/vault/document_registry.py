import json
from pathlib import Path


class DocumentRegistry:

    def __init__(self):

        self.registry_file = (
            Path("vault")
            / "document_registry.json"
        )

        self._initialize()

    def _initialize(self):

        if not self.registry_file.exists():

            self.registry_file.parent.mkdir(
                parents=True,
                exist_ok=True,
            )

            self._save(
                {
                    "documents": {}
                }
            )

    def _load(self):

        with open(
            self.registry_file,
            "r",
            encoding="utf-8",
        ) as file:

            return json.load(file)

    def _save(
        self,
        data,
    ):

        with open(
            self.registry_file,
            "w",
            encoding="utf-8",
        ) as file:

            json.dump(
                data,
                file,
                indent=4,
                ensure_ascii=False,
            )

    def register_document(
        self,
        metadata: dict,
    ):

        data = self._load()

        data["documents"][
            metadata["hash"]
        ] = metadata

        self._save(data)

    def is_registered(
        self,
        document_hash: str,
    ):

        data = self._load()

        return (
            document_hash
            in data["documents"]
        )

    def count_documents(self):

        data = self._load()

        return len(
            data["documents"]
        )

    def get_all_documents(self):

        data = self._load()

        return data["documents"]