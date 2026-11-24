from backend.storage.vault.pdf_text_extractor import (
    PdfTextExtractor,
)
from backend.storage.vault.price_line_discovery_pipeline import (
    PriceLineDiscoveryPipeline,
)


def main():

    pdf = (
        PdfTextExtractor()
    )

    pipeline = (
        PriceLineDiscoveryPipeline()
    )

    text = (
        pdf.extract_text(
            r"C:\Users\jerom\OneDrive\Desktop\NOVA TEST\GSA\Saint-Pourçain 2025.pdf"
        )
    )

    lines = (
        pipeline.discover(
            text
        )
    )

    print()
    print(
        "===== PRICE LINES ====="
    )
    print()

    for line in lines[:30]:

        print(line)

    print()


if __name__ == "__main__":
    main()