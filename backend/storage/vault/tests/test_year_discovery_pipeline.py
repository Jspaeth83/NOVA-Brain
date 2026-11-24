from backend.storage.vault.pdf_text_extractor import (
    PdfTextExtractor,
)
from backend.storage.vault.year_discovery_pipeline import (
    YearDiscoveryPipeline,
)


def main():

    pdf = (
        PdfTextExtractor()
    )

    pipeline = (
        YearDiscoveryPipeline()
    )

    text = (
        pdf.extract_text(
            r"C:\Users\jerom\OneDrive\Desktop\NOVA TEST\GSA\Burgondie 2026.pdf"
        )
    )

    results = (
        pipeline.discover(
            text
        )
    )

    print()
    print(
        "===== YEAR DISCOVERY ====="
    )
    print()

    print(
        f"Years : "
        f"{results['years_count']}"
    )

    print()

    for year in (
        results["years"]
    ):

        print(year)

    print()


if __name__ == "__main__":
    main()