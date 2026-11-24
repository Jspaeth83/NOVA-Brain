from pathlib import Path

from backend.storage.vault.pdf_text_extractor import (
    PdfTextExtractor,
)
from backend.storage.vault.product_candidate_extractor import (
    ProductCandidateExtractor,
)


def main():

    pdf = (
        PdfTextExtractor()
    )

    extractor = (
        ProductCandidateExtractor()
    )

    text = (
        pdf.extract_text(
            r"C:\Users\jerom\OneDrive\Desktop\NOVA TEST\GSA\Saint-Pourçain 2025.pdf"
        )
    )

    products = (
        extractor.extract(
            text
        )
    )

    print()
    print(
        "===== PRODUCT CANDIDATES ====="
    )
    print()

    for product in (
        products[:30]
    ):

        print(product)

    print()


if __name__ == "__main__":
    main()