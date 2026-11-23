from backend.storage.vault.domain_discovery_pipeline import (
    DomainDiscoveryPipeline,
)
from backend.storage.vault.pdf_text_extractor import (
    PdfTextExtractor,
)


def main():

    pdf = (
        PdfTextExtractor()
    )

    pipeline = (
        DomainDiscoveryPipeline()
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
        "===== DOMAIN DISCOVERY ====="
    )
    print()

    print(
        f"Domains : "
        f"{result['domains_count']}"
    )

    print()

    for domain in (
        result["domains"]
    ):

        print(domain)

    print()


if __name__ == "__main__":
    main()