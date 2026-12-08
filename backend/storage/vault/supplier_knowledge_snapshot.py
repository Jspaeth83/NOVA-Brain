class SupplierKnowledgeSnapshot:

    def build(
        self,
        supplier_discovery: dict,
        contact_discovery: dict,
        year_discovery: dict,
    ):

        return {
            "supplier":
            supplier_discovery[
                "supplier"
            ],
            "pdf_count":
            supplier_discovery[
                "pdf_count"
            ],
            "products_count":
            supplier_discovery[
                "products_count"
            ],
            "contacts_count":
            contact_discovery[
                "contacts_count"
            ],
            "years_count":
            year_discovery[
                "years_count"
            ],
            "products":
            supplier_discovery[
                "products"
            ],
            "emails":
            contact_discovery[
                "emails"
            ],
            "years":
            year_discovery[
                "years"
            ],
        }