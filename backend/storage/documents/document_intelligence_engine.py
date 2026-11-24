from backend.storage.context.registry_builder import (
    RegistryBuilder,
)

from backend.storage.documents.extracted_document import (
    ExtractedDocument,
)

from backend.storage.extractors.extractor_manager import (
    ExtractorManager,
)


class DocumentIntelligenceEngine:

    def __init__(
        self,
    ):

        self.registry_builder = (
            RegistryBuilder()
        )

        self.extractor_manager = (
            ExtractorManager()
        )

    def analyze_directory(
        self,
        root_path: str,
    ):

        documents = []

        records = (
            self.registry_builder.build(
                root_path
            )
        )

        for record in records:

            try:

                content = (
                    self.extractor_manager.extract(
                        record
                    )
                )

                document = (
                    ExtractedDocument(
                        record=record,
                        content=content,
                        extraction_success=True,
                    )
                )

            except Exception as e:

                document = (
                    ExtractedDocument(
                        record=record,
                        content="",
                        extraction_success=False,
                        extraction_error=str(e),
                    )
                )

            documents.append(
                document
            )

        return documents