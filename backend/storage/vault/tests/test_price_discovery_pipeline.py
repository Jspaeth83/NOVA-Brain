from backend.storage.vault.pdf_text_extractor import (
    PdfTextExtractor,
)
from backend.storage.vault.price_discovery_pipeline import (
    PriceDiscoveryPipeline,
)


def main():

    pdf = (
        PdfTextExtractor()
    )

    pipeline = (
        PriceDiscoveryPipeline()
    )

    text = (
        pdf.extract_text(
            r"C:\Users\jerom\OneDrive\Desktop\NOVA TEST\GSA\Saint-Pourçain 2025.pdf"
        )
    )

    result = (
        pipeline.discover(
            text
        )
    )

    print()
    print(
        "===== PRICE DISCOVERY ====="
    )
    print()

    print(
        f"Prices : "
        f"{result['prices_count']}"
    )

    print()

    for price in (
        result["prices"]
    ):

        print(price)

    print()


if __name__ == "__main__":
    main()