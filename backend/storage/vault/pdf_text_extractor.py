from pathlib import Path

from pypdf import PdfReader


class PdfTextExtractor:

    def extract_text(
        self,
        pdf_path: str,
    ):

        pdf_file = Path(
            pdf_path
        )

        if not pdf_file.exists():

            raise FileNotFoundError(
                f"Fichier introuvable : "
                f"{pdf_path}"
            )

        reader = PdfReader(
            str(pdf_file)
        )

        text_parts = []

        for page in reader.pages:

            page_text = (
                page.extract_text()
                or ""
            )

            text_parts.append(
                page_text
            )

        return "\n".join(
            text_parts
        )