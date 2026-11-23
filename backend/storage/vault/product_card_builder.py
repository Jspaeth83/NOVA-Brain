from datetime import datetime


class ProductCardBuilder:

    def build(
        self,
        product_name: str,
        supplier_name: str,
    ):

        return {
            "name": product_name,
            "supplier": supplier_name,
            "status": "active",
            "created_at": (
                datetime.now()
                .isoformat()
            ),
        }