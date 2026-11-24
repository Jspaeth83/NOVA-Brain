from backend.storage.vault.pdf_text_extractor import (
    PdfTextExtractor,
)
from backend.storage.vault.product_discovery_pipeline import (
    ProductDiscoveryPipeline,
)


def main():

    pdf = (
        PdfTextExtractor()
    )

    pipeline = (
        ProductDiscoveryPipeline()
    )

    text = (
        pdf.extract_text(
            r"C:\Users\jerom\OneDrive\Desktop\NOVA TEST\GSA\Saint-Pourçain 2025.pdf"
        )
    )

    results = (
        pipeline.discover(
            text
        )
    )

    print()
    print(
        "===== PRODUCT DISCOVERY ====="
    )
    print()

    for result in results:

        print(
            f"{result['name']} -> {result['type']}"
        )

    print()


if __name__ == "__main__":
    main()