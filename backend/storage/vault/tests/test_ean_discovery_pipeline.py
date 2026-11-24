from backend.storage.vault.ean_discovery_pipeline import (
    EanDiscoveryPipeline,
)
from backend.storage.vault.pdf_text_extractor import (
    PdfTextExtractor,
)


def main():

    pdf = (
        PdfTextExtractor()
    )

    pipeline = (
        EanDiscoveryPipeline()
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
        "===== EAN DISCOVERY ====="
    )
    print()

    print(
        f"EANs : "
        f"{result['eans_count']}"
    )

    print()

    for ean in (
        result["eans"]
    ):

        print(ean)

    print()


if __name__ == "__main__":
    main()