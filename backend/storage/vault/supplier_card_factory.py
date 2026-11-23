from backend.storage.vault.pdf_information_extractor import (
    PdfInformationExtractor,
)
from backend.storage.vault.pdf_text_extractor import (
    PdfTextExtractor,
)
from backend.storage.vault.supplier_card_builder import (
    SupplierCardBuilder,
)


class SupplierCardFactory:

    def __init__(self):

        self.text_extractor = (
            PdfTextExtractor()
        )

        self.info_extractor = (
            PdfInformationExtractor()
        )

        self.card_builder = (
            SupplierCardBuilder()
        )

    def build_from_pdf(
        self,
        supplier_name: str,
        pdf_path: str,
    ):

        text = (
            self.text_extractor.extract_text(
                pdf_path
            )
        )

        information = (
            self.info_extractor.extract(
                text
            )
        )

        aggregated = {
            "supplier_name":
            supplier_name,
            "emails":
            information[
                "emails"
            ],
            "years":
            information[
                "years"
            ],
            "products":
            information[
                "detected_products"
            ],
            "documents": 1,
        }

        return (
            self.card_builder.build(
                aggregated
            )
        )