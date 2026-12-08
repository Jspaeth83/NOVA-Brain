from backend.storage.vault.contact_discovery_pipeline import (
    ContactDiscoveryPipeline,
)
from backend.storage.vault.pdf_text_extractor import (
    PdfTextExtractor,
)


def main():

    pdf = (
        PdfTextExtractor()
    )

    pipeline = (
        ContactDiscoveryPipeline()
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
        "===== CONTACT DISCOVERY ====="
    )
    print()

    print(
        f"Contacts : "
        f"{results['contacts_count']}"
    )

    print()

    for email in (
        results["emails"]
    ):

        print(email)

    print()


if __name__ == "__main__":
    main()