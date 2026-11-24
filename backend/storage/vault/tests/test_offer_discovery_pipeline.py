from backend.storage.vault.offer_discovery_pipeline import (
    OfferDiscoveryPipeline,
)
from backend.storage.vault.pdf_text_extractor import (
    PdfTextExtractor,
)


def main():

    pdf = (
        PdfTextExtractor()
    )

    pipeline = (
        OfferDiscoveryPipeline()
    )

    text = (
        pdf.extract_text(
            r"C:\Users\jerom\OneDrive\Desktop\NOVA TEST\GSA\Saint-Pourçain 2025.pdf"
        )
    )

    offers = (
        pipeline.discover(
            text
        )
    )

    print()
    print(
        "===== OFFER DISCOVERY ====="
    )
    print()

    print(
        f"Offers : "
        f"{len(offers)}"
    )

    print()

    for offer in offers:

        print(
            offer
        )

    print()


if __name__ == "__main__":
    main()