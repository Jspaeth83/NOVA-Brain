class SupplierKnowledgeAggregator:

    def aggregate(
        self,
        supplier_name: str,
        supplier_records: list,
    ):

        emails = set()
        years = set()
        products = set()

        for record in supplier_records:

            emails.update(
                record.get(
                    "emails",
                    [],
                )
            )

            years.update(
                record.get(
                    "years",
                    [],
                )
            )

            products.update(
                record.get(
                    "detected_products",
                    [],
                )
            )

        return {
            "supplier_name":
            supplier_name,
            "emails":
            sorted(emails),
            "years":
            sorted(years),
            "products":
            sorted(products),
            "documents":
            len(
                supplier_records
            ),
        }