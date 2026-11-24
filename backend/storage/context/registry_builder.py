from pathlib import Path

from backend.storage.context.context_builder import (
    ContextBuilder,
)

from backend.storage.context.document_record import (
    DocumentRecord,
)


class RegistryBuilder:

    def __init__(self):

        self.context_builder = (
            ContextBuilder()
        )

    def build(
        self,
        root_path: str,
    ):

        records = []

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

            stat = file_path.stat()

            record = (
                DocumentRecord(
                    path=str(file_path),

                    supplier=context.supplier,

                    domain=context.domain,

                    category=context.category,

                    subcategory=context.subcategory,

                    document=context.document,

                    extension=context.extension,

                    size=stat.st_size,

                    modified_at=stat.st_mtime,
                )
            )

            records.append(
                record
            )

        return records