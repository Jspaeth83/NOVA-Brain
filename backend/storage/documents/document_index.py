from backend.storage.documents.extracted_document import (
    ExtractedDocument,
)


class DocumentIndex:

    def __init__(
        self,
    ):

        self.by_supplier = {}

        self.by_domain = {}

    def build(
        self,
        documents: list[
            ExtractedDocument
        ],
    ):

        self.by_supplier.clear()

        self.by_domain.clear()

        for document in documents:

            supplier = (
                document.record.supplier
            )

            domain = (
                document.record.domain
            )

            if supplier:

                self.by_supplier.setdefault(
                    supplier,
                    [],
                ).append(document)

            if domain:

                self.by_domain.setdefault(
                    domain,
                    [],
                ).append(document)