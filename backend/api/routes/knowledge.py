"""
Routes /knowledge-clients : liste des clients et ouverture de
leurs dossiers.

Meme principe que /suppliers : un chemin n'est rendu que s'il
existe reellement sur le disque.
"""

import unicodedata
from pathlib import Path

from fastapi import APIRouter

from backend.core.memory.memory_cache import (
    MemoryCache,
)
from backend.core.storage.workspace import (
    Workspace,
)

router = APIRouter()


def _plain(value: str) -> str:

    raw = str(value or "").strip().lower()

    decomposed = unicodedata.normalize(
        "NFKD", raw
    )

    return "".join(
        character
        for character in decomposed
        if not unicodedata.combining(character)
    )


def _folder_index() -> dict:

    documents = Workspace.current().documents()

    index = {}

    if not documents.exists():

        return index

    for folder in sorted(documents.rglob("*")):

        if not folder.is_dir():

            continue

        index.setdefault(
            _plain(folder.name),
            str(folder),
        )

    return index


@router.get("/knowledge-clients")
def get_clients():

    memory = MemoryCache.memory()

    sales = getattr(memory, "sales", [])

    index = _folder_index()

    names = sorted(
        {
            item.get("name", "")
            for item in memory.clients
            if item.get("name")
        }
    )

    result = []

    for name in names:

        rows = [
            sale
            for sale in sales
            if sale.client == name
        ]

        revenue = sum(
            sale.revenue for sale in rows
        )

        commission = sum(
            sale.commission for sale in rows
        )

        suppliers = {
            sale.supplier
            for sale in rows
            if sale.supplier
        }

        total = memory.total_revenue or 0.0

        result.append(
            {
                "name": name,
                "revenue": round(revenue, 2),
                "commission": round(
                    commission, 2
                ),
                "orders": len(rows),
                "suppliers": len(suppliers),
                "share": (
                    round(
                        revenue / total * 100, 2
                    )
                    if total > 0
                    else 0.0
                ),
                "folder": index.get(
                    _plain(name), ""
                ),
            }
        )

    result.sort(
        key=lambda item: item["revenue"],
        reverse=True,
    )

    return result


@router.get("/workspace-root")
def get_workspace_root():

    return {
        "root": str(
            Workspace.current().documents()
        ),
        "storage": str(
            Workspace.current().root()
        ),
    }
