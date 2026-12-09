"""
Route /tarifs : les catalogues fournisseurs.

CE QU'ELLE SERT :

une liste de PRODUITS — vins, bieres, spiritueux, epicerie —
chaque produit rattache a son fournisseur, puis a son marche,
puis a sa famille, puis a son type. Chaque produit porte le
DOCUMENT D'OU IL VIENT, avec son chemin, pour que l'interface
ouvre le bon tarif d'un clic via /open.

LE FOURNISSEUR VIENT DE L'EN-TETE DU DOCUMENT.

Les tarifs portent le nom de la maison qui les emet. Le
chercher dans le chemin du dossier donnait "Bieres" ou
"Tarifs" : des rayons, pas des fournisseurs.

Un document dont l'en-tete ne se lit pas (logo en image) n'a
pas de fournisseur lisible : il est alors regroupe sous
"Fournisseur non identifie", avec son document, plutot que
sous un nom invente.

POURQUOI LES PDF NE SONT PAS LUS, ET C'EST DELIBERE :

le lecteur ne lit que les documents dont la structure existe
vraiment dans le fichier : classeurs Excel, CSV, tableaux
Word. Un PDF ne range rien : ses colonnes doivent etre
deduites de la position des mots. Sur des PDF mis en page, un
prix se lit alors au mauvais sens — un palier de volume pris
pour le tarif de base, ou un prix public pris pour le tarif
professionnel. C'est ce qui s'est produit sur Brotte, Ducrot
et Ethic Drinks.

Un prix faux se propage dans un chiffre d'affaires. Un "n/c"
ne se propage pas. Les PDF sont donc listes dans
"documents_non_lus", avec leur chemin : l'utilisateur les
ouvre d'un clic et lit le tarif lui-meme.

CE QUE LA ROUTE NE FAIT PAS :

elle n'invente aucune valeur. Un champ absent vaut "n/c".
"""

from pathlib import Path
from typing import Any
from typing import Dict
from typing import List

from fastapi import APIRouter

from backend.core.storage.workspace import (
    Workspace,
)

router = APIRouter()

#
# Ce que la route tente de LIRE. Le PDF en est absent : il est
# liste, pas lu.
#
READABLE = (
    ".xlsx",
    ".xlsm",
    ".csv",
    ".docx",
)

#
# Ce que la route LISTE sans le lire : l'utilisateur l'ouvre.
#
LISTED = (
    ".pdf",
)

SUPPORTED = READABLE + LISTED

NA = "n/c"

UNKNOWN_SUPPLIER = "Fournisseur non identifie"

#
# Ce qui n'est jamais un fournisseur : un nom de dossier de
# classement. Sert de repli quand aucun en-tete n'est lisible,
# pour ne pas afficher "Bieres" ou "Tarifs" comme une maison.
#
GENERIC_FOLDERS = {
    "documents",
    "document",
    "imports",
    "import",
    "tarifs",
    "tarif",
    "suppliers",
    "supplier",
    "fournisseurs",
    "fournisseur",
    "divers",
    "archives",
    "clients",
    "ventes",
}


def _documents() -> List[Path]:

    root = Workspace.current().documents()

    if not root.exists():

        return []

    found = []

    for path in sorted(root.rglob("*")):

        if not path.is_file():

            continue

        if path.suffix.lower() not in SUPPORTED:

            continue

        found.append(path)

    return found


def _folder_supplier(path: Path) -> str:

    """
    Repli : le dossier parent, quand l'en-tete du document ne se
    lit pas. Un dossier de classement generique est saute.

    Ce nom n'est qu'une indication de rangement : la route le
    signale comme non identifie plutot que de le presenter comme
    un fournisseur sur.
    """

    root = Workspace.current().documents()

    try:

        relative = path.relative_to(root)

    except ValueError:

        relative = Path(path.name)

    for part in reversed(relative.parts[:-1]):

        name = part.strip()

        if name.lower() not in GENERIC_FOLDERS:

            return name

    return ""


@router.get("/tarifs")
def get_tarifs():

    """
    Tous les produits des catalogues, groupes par fournisseur,
    puis par marche, puis par type.
    """

    from backend.core.tarifs.tariff_reader import (
        read_catalog,
    )

    documents = _documents()

    products: List[Dict[str, Any]] = []

    read_documents = []

    unread_documents = []

    for path in documents:

        extension = path.suffix.lower()

        folder = _folder_supplier(path)

        #
        # Un PDF n'est pas lu : il est liste, avec son lien.
        #

        if extension in LISTED:

            unread_documents.append(
                {
                    "name": path.name,
                    "path": str(path),
                    "supplier": folder or NA,
                    "reason": (
                        "Tarif au format PDF : NOVA ne "
                        "reconstruit pas ses colonnes, pour "
                        "ne pas lire un prix au mauvais "
                        "sens. Ouvrez-le d'un clic."
                    ),
                }
            )

            continue

        found: List[Dict[str, Any]] = []

        header_supplier = ""

        try:

            found, header_supplier = read_catalog(
                str(path)
            )

        except Exception as error:

            found = []

            unread_documents.append(
                {
                    "name": path.name,
                    "path": str(path),
                    "supplier": folder or NA,
                    "reason": type(error).__name__,
                }
            )

            continue

        supplier = (
            header_supplier
            or folder
            or UNKNOWN_SUPPLIER
        )

        if not found:

            unread_documents.append(
                {
                    "name": path.name,
                    "path": str(path),
                    "supplier": supplier,
                    "reason": (
                        "Aucun tableau de produits "
                        "reconnu dans ce document."
                    ),
                }
            )

            continue

        read_documents.append(
            {
                "name": path.name,
                "path": str(path),
                "supplier": supplier,
                "read_from": (
                    "en-tete"
                    if header_supplier
                    else "dossier"
                ),
                "products": len(found),
            }
        )

        for product in found:

            item = dict(product)

            item["supplier"] = supplier

            item["document"] = path.name

            item["document_path"] = str(path)

            products.append(item)

    #
    # Groupement : fournisseur, puis marche (le document, ou le
    # bandeau de section), puis type. C'est l'ordre demande.
    #

    grouped: Dict[str, Any] = {}

    for product in products:

        supplier = product.get("supplier") or NA

        market = (
            product.get("market")
            or product.get("document")
            or NA
        )

        family = product.get("family") or NA

        color = product.get("color") or NA

        node = grouped.setdefault(
            supplier,
            {
                "supplier": supplier,
                "count": 0,
                "documents": [],
                "markets": {},
            },
        )

        node["count"] += 1

        if product["document"] not in [
            entry["name"]
            for entry in node["documents"]
        ]:

            node["documents"].append(
                {
                    "name": product["document"],
                    "path": product["document_path"],
                }
            )

        market_node = node["markets"].setdefault(
            market,
            {
                "market": market,
                "count": 0,
                "families": {},
            },
        )

        market_node["count"] += 1

        family_node = market_node[
            "families"
        ].setdefault(
            family,
            {
                "family": family,
                "count": 0,
                "types": {},
            },
        )

        family_node["count"] += 1

        type_node = family_node["types"].setdefault(
            color,
            {
                "color": color,
                "count": 0,
                "products": [],
            },
        )

        type_node["count"] += 1

        type_node["products"].append(product)

    def sorted_values(node: Dict[str, Any], key: str):

        return sorted(
            node.values(),
            key=lambda item: item.get(key, "").lower(),
        )

    suppliers = []

    for node in sorted(
        grouped.values(),
        key=lambda item: item["supplier"].lower(),
    ):

        markets = []

        for market in sorted_values(
            node["markets"], "market"
        ):

            families = []

            for family in sorted_values(
                market["families"], "family"
            ):

                types = []

                for kind in sorted_values(
                    family["types"], "color"
                ):

                    kind["products"].sort(
                        key=lambda item: (
                            str(
                                item.get("name", "")
                            ).lower()
                        )
                    )

                    types.append(kind)

                family["types"] = types

                families.append(family)

            market["families"] = families

            markets.append(market)

        node["markets"] = markets

        suppliers.append(node)

    return {
        "suppliers": suppliers,
        "products": len(products),
        "documents": read_documents,
        "documents_non_lus": unread_documents,
        "note": (
            "Un champ absent vaut 'n/c'. Le fournisseur est "
            "lu dans l'en-tete du tarif ; a defaut, il est "
            "marque 'Fournisseur non identifie' plutot que "
            "d'inventer un nom."
        ),
    }
