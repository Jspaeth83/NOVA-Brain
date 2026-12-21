"""Supplier statistics based on identified supplier and product records."""
from collections import defaultdict


class SupplierIntelligence:
    def analyze(self, memory) -> dict:
        suppliers = getattr(memory, "suppliers", []) or []
        products = getattr(memory, "products", []) or []
        supplier_products = defaultdict(set)
        for product in products:
            supplier = product.get("supplier")
            name = product.get("name")
            if supplier and name:
                supplier_products[str(supplier)].add(str(name))
        analysis = []
        for supplier in suppliers:
            name = supplier.get("name")
            if not name:
                continue
            analysis.append({
                "supplier": name,
                "product_count": len(supplier_products.get(str(name), set())),
                "active": None,  # Activity cannot be inferred from catalog presence.
            })
        analysis.sort(key=lambda row: row["product_count"], reverse=True)
        return {"supplier_count": len(analysis), "supplier_analysis": analysis}
