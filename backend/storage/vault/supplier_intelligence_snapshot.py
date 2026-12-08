class SupplierIntelligenceSnapshot:

    def build(
        self,
        supplier_snapshot: dict,
        domain_snapshot: dict,
        price_snapshot: dict,
    ):

        return {
            "supplier":
            supplier_snapshot[
                "supplier"
            ],
            "pdf_count":
            supplier_snapshot[
                "pdf_count"
            ],
            "products_count":
            supplier_snapshot[
                "products_count"
            ],
            "contacts_count":
            supplier_snapshot[
                "contacts_count"
            ],
            "years_count":
            supplier_snapshot[
                "years_count"
            ],
            "domains_count":
            domain_snapshot[
                "domains_count"
            ],
            "prices_count":
            price_snapshot[
                "prices_count"
            ],
            "products":
            supplier_snapshot[
                "products"
            ],
            "emails":
            supplier_snapshot[
                "emails"
            ],
            "years":
            supplier_snapshot[
                "years"
            ],
            "domains":
            domain_snapshot[
                "domains"
            ],
            "prices":
            price_snapshot[
                "prices"
            ],
        }