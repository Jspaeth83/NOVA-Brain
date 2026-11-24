from pathlib import Path

from openpyxl import load_workbook

from backend.storage.context.document_record import (
    DocumentRecord,
)

from backend.storage.extractors.base_extractor import (
    BaseExtractor,
)


class XlsxExtractor(
    BaseExtractor
):

    def supports(
        self,
        record: DocumentRecord,
    ) -> bool:

        return record.extension in [
            ".xlsx",
            ".xlsm",
        ]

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

            workbook = load_workbook(
                filename=str(file_path),
                data_only=True,
            )

            text_parts = []

            for sheet in workbook.worksheets:

                text_parts.append(
                    f"\n=== SHEET: {sheet.title} ===\n"
                )

                for row in sheet.iter_rows(
                    values_only=True
                ):

                    values = []

                    for cell in row:

                        if cell is None:

                            continue

                        values.append(
                            str(cell)
                        )

                    if values:

                        text_parts.append(
                            " | ".join(values)
                        )

            return "\n".join(
                text_parts
            )

        except Exception as e:

            return (
                f"XLSX_EXTRACTION_ERROR: {e}"
            )