"""
Routes /suppliers : liste des fournisseurs et ouverture de leurs
dossiers.

Chaque fournisseur porte le chemin REEL de son dossier dans
l'espace de travail. L'interface s'en sert pour l'ouvrir dans
l'explorateur, par Tauri.

Aucun chemin n'est construit a la volee : il est verifie, ou il
n'est pas rendu.
"""

from fastapi import APIRouter

from backend.core.memory.memory_cache import (
    MemoryCache,
)
from backend.core.storage.workspace import (
    Workspace,
)
from backend.intelligence.opportunity_detector import (
    OpportunityDetector,
)

router = APIRouter()


def _folder_index():

    """
    Dossiers presents sous "documents", par nom normalise. Sert a
    retrouver le dossier d'un fournisseur sans le deviner : on ne
    rend un chemin que s'il existe.
    """

    import unicodedata

    def plain(value: str) -> str:

        raw = str(value or "").strip().lower()

        decomposed = unicodedata.normalize(
            "NFKD", raw
        )

        return "".join(
            character
            for character in decomposed
            if not unicodedata.combining(character)
        )

    documents = Workspace.current().documents()

    index = {}

    if not documents.exists():

        return index

    for folder in sorted(
        documents.rglob("*")
    ):

        if not folder.is_dir():

            continue

        index.setdefault(
            plain(folder.name),
            str(folder),
        )

    return index


@router.get("/suppliers")
def get_suppliers():

    memory = MemoryCache.memory()

    builder = MemoryCache.last_builder()

    detection = OpportunityDetector().detect(
        getattr(memory, "sales", [])
    )

    totals = {
        row["supplier"]: row
        for row in detection.get(
            "supplier_dependency",
            [],
        )
    }

    by_supplier = getattr(
        memory, "sales", []
    )

    index = _folder_index()

    import unicodedata

    def plain(value: str) -> str:

        raw = str(value or "").strip().lower()

        decomposed = unicodedata.normalize(
            "NFKD", raw
        )

        return "".join(
            character
            for character in decomposed
            if not unicodedata.combining(character)
        )

    names = sorted(
        {
            item.get("name", "")
            for item in memory.suppliers
            if item.get("name")
        }
    )

    result = []

    for name in names:

        revenue = sum(
            sale.revenue
            for sale in by_supplier
            if sale.supplier == name
        )

        commission = sum(
            sale.commission
            for sale in by_supplier
            if sale.supplier == name
        )

        clients = {
            sale.client
            for sale in by_supplier
            if sale.supplier == name
            and sale.client
        }

        products = len(
            [
                item
                for item in memory.products
                if (item.get("supplier") or "")
                == name
            ]
        )

        total = memory.total_revenue or 0.0

        result.append(
            {
                "name": name,
                "revenue": round(revenue, 2),
                "commission": round(
                    commission, 2
                ),
                "share": (
                    round(
                        revenue / total * 100, 2
                    )
                    if total > 0
                    else 0.0
                ),
                "clients": len(clients),
                "products": products,
                "folder": index.get(
                    plain(name), ""
                ),
            }
        )

    result.sort(
        key=lambda item: item["revenue"],
        reverse=True,
    )

    return result
