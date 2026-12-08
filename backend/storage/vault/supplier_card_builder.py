from datetime import datetime


class SupplierCardBuilder:

    def build(
        self,
        aggregated_knowledge: dict,
    ):

        return {
            "supplier_name":
            aggregated_knowledge[
                "supplier_name"
            ],
            "created_at":
            datetime.now().isoformat(),
            "documents":
            aggregated_knowledge[
                "documents"
            ],
            "products_count":
            len(
                aggregated_knowledge[
                    "products"
                ]
            ),
            "emails":
            aggregated_knowledge[
                "emails"
            ],
            "years":
            aggregated_knowledge[
                "years"
            ],
            "products":
            aggregated_knowledge[
                "products"
            ],
            "status": "active",
        }