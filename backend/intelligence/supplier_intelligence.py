from collections import defaultdict


class SupplierIntelligence:

    def analyze(
        self,
        memory,
    ) -> dict:

        suppliers = (
            memory.suppliers
        )

        products = (
            memory.products
        )

        supplier_products = (
            defaultdict(set)
        )

        for product in products:

            supplier = (
                product.get(
                    "supplier"
                )
            )

            product_name = (
                product.get(
                    "name"
                )
            )

            if (
                not supplier
                or not product_name
            ):
                continue

            supplier_products[
                supplier
            ].add(
                product_name
            )

        supplier_analysis = []

        for supplier in suppliers:

            supplier_name = (
                supplier.get(
                    "name",
                    "",
                )
            )

            product_count = len(
                supplier_products.get(
                    supplier_name,
                    set(),
                )
            )

            supplier_analysis.append(
                {
                    "supplier": (
                        supplier_name
                    ),
                    "product_count": (
                        product_count
                    ),
                    "active": True,
                }
            )

        supplier_analysis.sort(
            key=lambda x: (
                x[
                    "product_count"
                ]
            ),
            reverse=True,
        )

        return {
            "supplier_count": len(
                suppliers
            ),
            "supplier_analysis": (
                supplier_analysis
            ),
        }