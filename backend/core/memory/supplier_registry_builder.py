from backend.core.memory.supplier_entity_extractor import (
    SupplierEntityExtractor,
)


class SupplierRegistryBuilder:

    def __init__(self):

        self.extractor = (
            SupplierEntityExtractor()
        )

    def build(
        self,
        documents,
    ):

        suppliers = set()

        for document in documents:

            if not document.extraction_success:
                continue

            results = (
                self.extractor.extract(
                    document
                )
            )

            suppliers.update(
                results
            )

        return sorted(
            list(suppliers)
        )