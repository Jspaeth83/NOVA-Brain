from pathlib import Path

from backend.storage.vault.document_classifier import (
    DocumentClassifier,
)


class DocumentInventoryBuilder:

    def __init__(self):

        self.classifier = (
            DocumentClassifier()
        )

    def build(
        self,
        folder_path: str,
    ):

        inventory = []

        for file_path in Path(
            folder_path
        ).rglob("*"):

            if not file_path.is_file():

                continue

            document_type = (
                self.classifier.classify(
                    str(file_path)
                )
            )

            inventory.append(
                {
                    "filename":
                    file_path.name,
                    "type":
                    document_type,
                }
            )

        return inventory