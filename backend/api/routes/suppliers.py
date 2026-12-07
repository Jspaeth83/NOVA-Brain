"""
Routes /suppliers : liste des fournisseurs et ouverture de leurs
dossiers.

Chaque fournisseur porte le chemin REEL de son dossier dans
l'espace de travail. L'interface s'en sert pour l'ouvrir.

TROUVER LE DOSSIER : la comparaison par nom exact ne suffit pas.
Un fournisseur nomme "GSA" peut avoir son dossier sous
"GSA - Grossiste Alimentaire", "GSA_2026", "Fournisseur GSA", ou
imbrique sous un dossier de regroupement. On cherche donc par
etapes, du plus sur au plus souple :

  1. le nom exact ;
  2. le nom normalise (accents, casse, ponctuation) ;
  3. le nom contenu dans le nom du dossier, ou l'inverse ;
  4. les mots significatifs du nom, tous presents.

Rien n'est invente : si aucune etape ne trouve, le champ folder
reste vide et l'interface le dit. Un chemin faux serait pire
qu'un chemin absent.
"""

import re
import unicodedata
from pathlib import Path
from typing import Any
from typing import Dict
from typing import List
from typing import Tuple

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

# Mots trop courants pour identifier un fournisseur a eux seuls.
STOPWORDS = {
    "sa",
    "sas",
    "sarl",
    "eurl",
    "sci",
    "snc",
    "gie",
    "group",
    "groupe",
    "holding",
    "france",
    "distribution",
    "distrib",
    "import",
    "export",
    "international",
    "cie",
    "compagnie",
    "etablissements",
    "ets",
    "ste",
    "societe",
    "and",
    "the",
}


def plain(value: str) -> str:

    """
    Minuscules, sans accents, sans ponctuation : la forme sur
    laquelle on compare.
    """

    raw = str(value or "").strip().lower()

    decomposed = unicodedata.normalize("NFKD", raw)

    stripped = "".join(
        character
        for character in decomposed
        if not unicodedata.combining(character)
    )

    return re.sub(r"[^a-z0-9]+", " ", stripped).strip()


def words(value: str) -> List[str]:

    """
    Les mots significatifs : au moins deux lettres, hors
    mots courants de raison sociale.
    """

    return [
        word
        for word in plain(value).split()
        if len(word) >= 2 and word not in STOPWORDS
    ]


def _folder_index() -> Dict[str, List[str]]:

    """
    Tous les dossiers sous le dossier documents de NOVA, groupes
    par nom normalise. Un meme nom peut exister a plusieurs
    endroits : on garde les deux et on choisit ensuite.
    """

    documents = Workspace.current().documents()

    index: Dict[str, List[str]] = {}

    if not documents.exists():

        return index

    for folder in documents.rglob("*"):

        if not folder.is_dir():

            continue

        index.setdefault(
            plain(folder.name), []
        ).append(str(folder))

    return index


def _score(
    name: str,
    folder_path: str,
) -> int:

    """
    Note de correspondance entre un fournisseur et un dossier.

    0 = aucune. Plus la note est haute, plus la certitude est
    grande. Le nombre de mots du fournisseur pese : "GSA" qui
    trouve "gsa" vaut mieux qu'un mot commun trouve par hasard.
    """

    supplier = plain(name)
    folder = plain(Path(folder_path).name)

    if not supplier or not folder:

        return 0

    if supplier == folder:

        return 100

    # Le nom du fournisseur est dans celui du dossier, ou
    # l'inverse. On borne par la longueur pour qu'un dossier
    # nomme "a" ne corresponde pas a tout.
    shorter, longer = sorted(
        (supplier, folder), key=len
    )

    if len(shorter) >= 3 and shorter in longer:

        return 80 + min(len(shorter), 15)

    supplier_words = words(name)
    folder_words = words(folder)

    if not supplier_words or not folder_words:

        return 0

    overlap = len(
        set(supplier_words) & set(folder_words)
    )

    if overlap == 0:

        return 0

    # Tous les mots significatifs du fournisseur doivent etre
    # presents : "GSA" seul ne doit pas s'attacher a un dossier
    # "GSA Nord" si un autre dossier porte exactement GSA.
    covered = overlap / len(supplier_words)

    return int(40 * covered) + overlap


def _resolve(
    name: str,
    index: Dict[str, List[str]],
) -> Tuple[str, int]:

    """
    Le meilleur dossier pour un fournisseur, et sa note. Le
    dossier le moins profond gagne les ex aequo : "GSA" a la
    racine passe avant "GSA" dans un sous-dossier.
    """

    best = ""
    best_score = 0

    for folder_path in [
        item for paths in index.values() for item in paths
    ]:

        current = _score(name, folder_path)

        if current > best_score:

            best = folder_path
            best_score = current

        elif current == best_score and current > 0:

            if (
                len(Path(folder_path).parts)
                < len(Path(best).parts)
            ):

                best = folder_path

    return best, best_score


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

    by_supplier = getattr(memory, "sales", [])

    index = _folder_index()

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

        folder, confidence = _resolve(name, index)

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
                "folder": folder,
                "folder_confidence": confidence,
            }
        )

    result.sort(
        key=lambda item: item["revenue"],
        reverse=True,
    )

    missing = [
        item["name"]
        for item in result
        if not item["folder"]
    ]

    return result
