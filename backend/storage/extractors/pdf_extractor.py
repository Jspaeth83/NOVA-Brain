from pathlib import Path

from pypdf import PdfReader

from backend.storage.context.document_record import (
    DocumentRecord,
)

from backend.storage.extractors.base_extractor import (
    BaseExtractor,
)


class PdfExtractor(
    BaseExtractor
):

    def supports(
        self,
        record: DocumentRecord,
    ) -> bool:

        return (
            record.extension
            == ".pdf"
        )

    def extract(
        self,
        record: DocumentRecord,
    ) -> str:

        file_path = Path(
            record.path
        )

        if not file_path.exists():

            return ""

        try:

            reader = PdfReader(
                str(file_path)
            )

            text_parts = []

            for page in reader.pages:

                text = (
                    page.extract_text()
                )

                if text:

                    text_parts.append(
                        text
                    )

            return "\n".join(
                text_parts
            )

        except Exception as e:

            return (
                f"PDF_EXTRACTION_ERROR: {e}"
            )