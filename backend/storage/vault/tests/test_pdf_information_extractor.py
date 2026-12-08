from pathlib import Path

from backend.storage.vault.pdf_information_extractor import (
    PdfInformationExtractor,
)
from backend.storage.vault.pdf_text_extractor import (
    PdfTextExtractor,
)


def main():

    text_extractor = (
        PdfTextExtractor()
    )

    info_extractor = (
        PdfInformationExtractor()
    )

    pdf_file = Path(
        r"C:\Users\jerom\OneDrive\Desktop\NOVA TEST\GSA\Saint-Pourçain 2025.pdf"
    )

    text = (
        text_extractor.extract_text(
            str(pdf_file)
        )
    )

    information = (
        info_extractor.extract(
            text
        )
    )

    print()
    print(
        "===== PDF INFORMATION ====="
    )
    print()

    for key, value in (
        information.items()
    ):

        print(
            f"{key} : {value}"
        )

    print()


if __name__ == "__main__":
    main()