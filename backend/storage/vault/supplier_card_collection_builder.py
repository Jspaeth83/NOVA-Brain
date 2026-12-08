from pathlib import Path

from backend.storage.vault.pdf_information_extractor import (
    PdfInformationExtractor,
)
from backend.storage.vault.pdf_text_extractor import (
    PdfTextExtractor,
)
from backend.storage.vault.supplier_knowledge_aggregator import (
    SupplierKnowledgeAggregator,
)
from backend.storage.vault.supplier_card_builder import (
    SupplierCardBuilder,
)


class SupplierCardCollectionBuilder:

    def __init__(self):

        self.text_extractor = (
            PdfTextExtractor()
        )

        self.info_extractor = (
            PdfInformationExtractor()
        )

        self.aggregator = (
            SupplierKnowledgeAggregator()
        )

        self.card_builder = (
            SupplierCardBuilder()
        )

    def build_supplier_card(
        self,
        supplier_name: str,
        supplier_folder: str,
    ):

        folder = Path(
            supplier_folder
        )

        records = []

        for pdf_file in folder.glob(
            "*.pdf"
        ):

            text = (
                self.text_extractor.extract_text(
                    str(pdf_file)
                )
            )

            information = (
                self.info_extractor.extract(
                    text
                )
            )

            records.append(
                information
            )

        aggregated = (
            self.aggregator.aggregate(
                supplier_name,
                records,
            )
        )

        return (
            self.card_builder.build(
                aggregated
            )
        )