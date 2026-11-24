from pathlib import Path

from backend.storage.context.context_builder import (
    ContextBuilder,
)


class DocumentRegistry:

    def __init__(self):

        self.context_builder = (
            ContextBuilder()
        )

    def scan(
        self,
        root_path: str,
    ):

        documents = []

        root = Path(
            root_path
        )

        for file_path in root.rglob("*"):

            if not file_path.is_file():

                continue

            context = (
                self.context_builder.build(
                    str(file_path)
                )
            )

            documents.append(
                context
            )

        return documents