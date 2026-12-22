"""Supplier facts from memory, with explicit document associations preferred."""
import re
import unicodedata
from fastapi import APIRouter
from backend.core.memory.memory_cache import MemoryCache
from backend.core.storage.workspace import Workspace
from backend.api.routes.supplier_links import _read, _folder, _lock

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
    for folder in root.rglob("*"):
        try:
            if folder.is_dir() and not folder.is_symlink():
                key = plain(folder.name)
                if key:
                    index.setdefault(key, []).append(str(folder.resolve()))
        except (OSError, PermissionError):
            continue
    return index


@router.get("/suppliers")
def get_suppliers():
    memory = MemoryCache.memory()
    sales = getattr(memory, "sales", []) or []
    names = sorted({str(item.get("name", "")).strip() for item in (memory.suppliers or []) if item.get("name")})
    index = _folder_index()
    with _lock:
        manual = _read()
    total = memory.total_revenue or 0.0
    result = []
    for name in names:
        supplier_sales = [sale for sale in sales if sale.supplier == name]
        revenue = sum(sale.revenue for sale in supplier_sales)
        commission = sum(sale.commission for sale in supplier_sales)
        clients = {sale.client for sale in supplier_sales if sale.client}
        products = sum(1 for item in (memory.products or []) if (item.get("supplier") or "") == name)
        folders = []
        for relative in manual.get(name, []):
            try:
                folders.append(str(_folder(relative)))
            except Exception:
                continue
        if not folders:
            matches = index.get(plain(name), [])
            if len(matches) == 1:
                folders = matches
        result.append({
            "name": name,
            "revenue": round(revenue, 2),
            "commission": round(commission, 2),
            "share": round(revenue / total * 100, 2) if total > 0 else 0.0,
            "clients": len(clients),
            "products": products,
            "folder": folders[0] if folders else "",
            "folders": folders,
            "folder_confidence": 100 if folders else 0,
            "known": True,
        })
    return sorted(result, key=lambda item: (-item["revenue"], item["name"].casefold()))


@router.get("/suppliers/roots")
def get_supplier_roots():
    workspace = Workspace.current()
    return {"documents": str(workspace.documents()), "root": str(workspace.root())}
