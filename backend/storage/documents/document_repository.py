from backend.storage.documents.extracted_document import (
    ExtractedDocument,
)


class DocumentRepository:

    def __init__(
        self,
    ):

        self.documents: list[
            ExtractedDocument
        ] = []

    def add(
        self,
        document: ExtractedDocument,
    ) -> None:

        self.documents.append(
            document
        )

    def add_many(
        self,
        documents: list[
            ExtractedDocument
        ],
    ) -> None:

        self.documents.extend(
            documents
        )

    def count(
        self,
    ) -> int:

        return len(
            self.documents
        )

    def all(
        self,
    ) -> list[
        ExtractedDocument
    ]:

        return self.documents

    def clear(
        self,
    ) -> None:

        self.documents.clear()

    def get_by_supplier(
        self,
        supplier: str,
    ) -> list[
        ExtractedDocument
    ]:

        return [
            document
            for document
            in self.documents
            if (
                document.record.supplier
                == supplier
            )
        ]

    def get_by_domain(
        self,
        domain: str,
    ) -> list[
        ExtractedDocument
    ]:

        return [
            document
            for document
            in self.documents
            if (
                document.record.domain
                == domain
            )
        ]

    def successful(
        self,
    ) -> list[
        ExtractedDocument
    ]:

        return [
            document
            for document
            in self.documents
            if (
                document.extraction_success
            )
        ]

    def failed(
        self,
    ) -> list[
        ExtractedDocument
    ]:

        return [
            document
            for document
            in self.documents
            if not (
                document.extraction_success
            )
        ]