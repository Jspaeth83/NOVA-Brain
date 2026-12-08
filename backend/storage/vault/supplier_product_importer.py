from pathlib import Path

from backend.storage.vault.pdf_information_extractor import (
    PdfInformationExtractor,
)
from backend.storage.vault.pdf_text_extractor import (
    PdfTextExtractor,
)
from backend.storage.vault.product_registry import (
    ProductRegistry,
)


class SupplierProductImporter:

    def __init__(self):

        self.text_extractor = (
            PdfTextExtractor()
        )

        self.info_extractor = (
            PdfInformationExtractor()
        )

        self.registry = (
            ProductRegistry()
        )

    def import_supplier(
        self,
        supplier_name: str,
        supplier_folder: str,
    ):

        folder = Path(
            supplier_folder
        )

        discovered_products = set()

        for pdf_file in folder.glob(
            "*.pdf"
        ):

            text = (
                self.text_extractor.extract_text(
                    str(pdf_file)
                )
            )

            info = (
                self.info_extractor.extract(
                    text
                )
            )

            discovered_products.update(
                info[
                    "detected_products"
                ]
            )

        products = sorted(
            discovered_products
        )

        self.registry.register_products(
            supplier_name,
            products,
        )

        return products