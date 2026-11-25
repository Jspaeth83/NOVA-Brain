class SupplierEntityExtractor:

    def extract(
        self,
        document,
    ):

        supplier = (
            document.record.supplier
        )

        if not supplier:
            return []

        return [supplier]