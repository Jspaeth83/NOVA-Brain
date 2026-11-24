from pathlib import Path

from docx import Document

from backend.storage.context.document_record import (
    DocumentRecord,
)

from backend.storage.extractors.base_extractor import (
    BaseExtractor,
)


class DocxExtractor(
    BaseExtractor
):

    def supports(
        self,
        record: DocumentRecord,
    ) -> bool:

        return (
            record.extension
            == ".docx"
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

            document = Document(
                str(file_path)
            )

            text_parts = []

            for paragraph in (
                document.paragraphs
            ):

                text = (
                    paragraph.text
                ).strip()

                if text:

                    text_parts.append(
                        text
                    )

            return "\n".join(
                text_parts
            )

        except Exception as e:

            return (
                f"DOCX_EXTRACTION_ERROR: {e}"
            )