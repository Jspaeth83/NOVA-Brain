from pathlib import Path

from backend.storage.vault.pdf_text_extractor import (
    PdfTextExtractor,
)


def main():

    extractor = (
        PdfTextExtractor()
    )

    supplier_folder = Path(
        r"C:\Users\jerom\OneDrive\Desktop\NOVA TEST\GSA"
    )

    for pdf_file in (
        supplier_folder.glob(
            "*.pdf"
        )
    ):

        print()
        print(
            "=" * 60
        )

        print(
            pdf_file.name
        )

        print(
            "=" * 60
        )

        text = (
            extractor.extract_text(
                str(pdf_file)
            )
        )

        print(
            text[:3000]
        )

        print()


if __name__ == "__main__":
    main()