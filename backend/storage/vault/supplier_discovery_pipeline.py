from pathlib import Path

from backend.storage.vault.pdf_text_extractor import (
    PdfTextExtractor,
)
from backend.storage.vault.product_discovery_pipeline import (
    ProductDiscoveryPipeline,
)


class SupplierDiscoveryPipeline:

    def __init__(self):

        self.pdf_extractor = (
            PdfTextExtractor()
        )

        self.product_pipeline = (
            ProductDiscoveryPipeline()
        )

    def discover(
        self,
        supplier_name: str,
        supplier_folder: str,
    ):

        folder = Path(
            supplier_folder
        )

        products = set()

        pdf_count = 0

        for pdf_file in folder.glob(
            "*.pdf"
        ):

            pdf_count += 1

            text = (
                self.pdf_extractor.extract_text(
                    str(pdf_file)
                )
            )

            results = (
                self.product_pipeline.discover(
                    text
                )
            )

            for result in results:

                if (
                    result["type"]
                    == "PRODUCT"
                ):

                    products.add(
                        result["name"]
                    )

        return {
            "supplier":
            supplier_name,
            "pdf_count":
            pdf_count,
            "products_count":
            len(products),
            "products":
            sorted(products),
        }