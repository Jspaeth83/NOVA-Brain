from backend.storage.context.document_record import (
    DocumentRecord,
)

from backend.storage.extractors.base_extractor import (
    BaseExtractor,
)

from backend.storage.extractors.pdf_extractor import (
    PdfExtractor,
)

from backend.storage.extractors.docx_extractor import (
    DocxExtractor,
)

from backend.storage.extractors.xlsx_extractor import (
    XlsxExtractor,
)

from backend.storage.extractors.csv_extractor import (
    CsvExtractor,
)


class ExtractorManager:

    def __init__(self):

        self.extractors: list[
            BaseExtractor
        ] = [
            PdfExtractor(),
            DocxExtractor(),
            XlsxExtractor(),
            CsvExtractor(),
        ]

    def get_extractor(
        self,
        record: DocumentRecord,
    ) -> BaseExtractor | None:

        for extractor in (
            self.extractors
        ):

            if extractor.supports(
                record
            ):

                return extractor

        return None

    def extract(
        self,
        record: DocumentRecord,
    ) -> str:

        extractor = (
            self.get_extractor(
                record
            )
        )

        if extractor is None:

            return ""

        return extractor.extract(
            record
        )