"""Tariff catalog based on the same workspace memory as the rest of NOVA."""
import math
from fastapi import APIRouter
from backend.core.memory.memory_cache import MemoryCache

router = APIRouter()


@router.get("/offers")
def get_offers():
    memory = MemoryCache.memory()
    offers = []
    for product in memory.products:
        name = product.get("name")
        if not name:
            continue
        try:
            price = float(product.get("price"))
        except (TypeError, ValueError):
            continue
        if not math.isfinite(price) or price <= 0:
            continue
        offers.append({
            "supplier": product.get("supplier") or "",
            "product": name,
            "ean13": product.get("ean") or "",
            "price": round(price, 2),
            "currency": "EUR",
            "status": "detectee",
        })
    offers.sort(key=lambda item: (str(item["supplier"]).casefold(), str(item["product"]).casefold()))
    return offers


@router.get("/quotes")
def get_quotes():
    MemoryCache.memory()
    builder = MemoryCache.last_builder()
    documents = [
        document
        for document in getattr(builder, "classified_documents", [])
        if document.get("kind") == "devis"
    ]
    return {"documents": documents, "count": len(documents)}
