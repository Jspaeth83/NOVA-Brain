"""Supplier facts come from business memory; folders are independent documents.

Only a unique exact normalized directory name is automatically linked.
Ambiguous and nested directories remain accessible through /documents/tree.
"""
import re
import unicodedata
from pathlib import Path
from fastapi import APIRouter
from backend.core.memory.memory_cache import MemoryCache
from backend.core.storage.workspace import Workspace

router = APIRouter()


def plain(value: str) -> str:
    text = unicodedata.normalize("NFKD", str(value or "").casefold())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def _folder_index():
    root = Workspace.current().documents()
    index = {}
    if not root.is_dir():
        return index
    try:
        folders = root.rglob("*")
        for folder in folders:
            try:
                if folder.is_dir() and not folder.is_symlink():
                    key = plain(folder.name)
                    if key:
                        index.setdefault(key, []).append(str(folder.resolve()))
            except (OSError, PermissionError):
                continue
    except (OSError, PermissionError):
        pass
    return index


@router.get("/suppliers")
def get_suppliers():
    memory = MemoryCache.memory()
    sales = getattr(memory, "sales", []) or []
    names = sorted({str(item.get("name", "")).strip() for item in (memory.suppliers or []) if item.get("name")})
    index = _folder_index()
    total = memory.total_revenue or 0.0
    result = []
    for name in names:
        supplier_sales = [sale for sale in sales if sale.supplier == name]
        revenue = sum(sale.revenue for sale in supplier_sales)
        commission = sum(sale.commission for sale in supplier_sales)
        clients = {sale.client for sale in supplier_sales if sale.client}
        products = sum(1 for item in (memory.products or []) if (item.get("supplier") or "") == name)
        matches = index.get(plain(name), [])
        # Never guess between duplicate folder names or fuzzy matches.
        folder = matches[0] if len(matches) == 1 else ""
        result.append({
            "name": name,
            "revenue": round(revenue, 2),
            "commission": round(commission, 2),
            "share": round(revenue / total * 100, 2) if total > 0 else 0.0,
            "clients": len(clients),
            "products": products,
            "folder": folder,
            "folder_confidence": 100 if folder else 0,
            "known": True,
        })
    return sorted(result, key=lambda item: (-item["revenue"], item["name"].casefold()))


@router.get("/suppliers/roots")
def get_supplier_roots():
    workspace = Workspace.current()
    return {"documents": str(workspace.documents()), "root": str(workspace.root())}
