import csv

from pathlib import Path

from backend.storage.context.document_record import (
    DocumentRecord,
)

from backend.storage.extractors.base_extractor import (
    BaseExtractor,
)


class CsvExtractor(
    BaseExtractor
):

    def supports(
        self,
        record: DocumentRecord,
    ) -> bool:

        return (
            record.extension
            == ".csv"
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

            text_parts = []

            with open(
                file_path,
                mode="r",
                encoding="utf-8",
                errors="ignore",
                newline="",
            ) as csv_file:

                reader = csv.reader(
                    csv_file
                )

                for row in reader:

                    values = []

                    for cell in row:

                        if (
                            cell is None
                        ):

                            continue

                        value = (
                            str(cell)
                            .strip()
                        )

                        if value:

                            values.append(
                                value
                            )

                    if values:

                        text_parts.append(
                            " | ".join(
                                values
                            )
                        )

            return "\n".join(
                text_parts
            )

        except Exception as e:

            return (
                f"CSV_EXTRACTION_ERROR: {e}"
            )