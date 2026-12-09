"""
Route /tarifs : les catalogues fournisseurs.

CE QU'ELLE SERT :

une liste de PRODUITS — bieres, vins, spiritueux, sans alcool,
soft — chaque produit rattache a son univers, puis a son
fournisseur, puis a sa famille, puis a son type. Chaque produit
porte le DOCUMENT D'OU IL VIENT, avec son chemin, pour que
l'interface ouvre le bon tarif d'un clic via /open.

L'ORDRE DE GROUPEMENT EST CELUI DEMANDE :

  univers (Bieres, Vins, Spiritueux, Sans alcool, Soft)
    -> fournisseur (lu dans l'en-tete du tarif)
      -> famille ("ENERGY DRINK", "CRAFT", une region...)
        -> type (couleur, marque)

L'univers vient du LECTEUR, qui le deduit des noms de produits
du document — un tarif de vins ne dit pas toujours "vin", mais
ses produits disent Gewurztraminer ou Riesling. Un document dont
l'univers ne se lit pas est range sous "Univers non precise" :
l'utilisateur le corrigera par le menu, plutot que de lire un
classement invente.

LE FOURNISSEUR VIENT DE L'EN-TETE DU DOCUMENT.

Les tarifs portent le nom de la maison qui les emet. Le chercher
dans le chemin du dossier donnait "Bieres" ou "Tarifs" : des
rayons, pas des fournisseurs. Un document dont l'en-tete ne se
lit pas (logo en image) est marque "Fournisseur non identifie",
jamais sous un nom invente.

POURQUOI LES PDF NE SONT PAS LUS, ET C'EST DELIBERE :

le lecteur ne lit que les documents dont la structure existe
vraiment dans le fichier : classeurs Excel, CSV, tableaux Word.
Un PDF ne range rien : ses colonnes doivent etre deduites de la
position des mots. Sur des PDF mis en page, un prix se lit alors
au mauvais sens — un palier de volume pris pour le tarif de
base, ou un prix public pris pour le tarif professionnel. C'est
ce qui s'est produit sur Brotte, Ducrot et Ethic Drinks.

Un prix faux se propage dans un chiffre d'affaires. Un "n/c" ne
se propage pas. Les PDF sont donc listes dans
"documents_non_lus", avec leur chemin : l'utilisateur les ouvre
d'un clic et lit le tarif lui-meme.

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

READABLE = (
    ".xlsx",
    ".xlsm",
    ".csv",
    ".docx",
)

LISTED = (
    ".pdf",
)

SUPPORTED = READABLE + LISTED

NA = "n/c"

UNKNOWN_SUPPLIER = "Fournisseur non identifie"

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


def _folder_hint(path: Path) -> str:

    """
    Le dossier parent, quand l'en-tete du document ne se lit pas.
    Un dossier de classement generique est saute : il ne nomme
    pas une maison.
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
    Tous les produits des catalogues, groupes par univers, puis
    par fournisseur, puis par famille, puis par type.
    """

    from backend.core.tarifs.tariff_reader import (
        read_catalog,
        UNKNOWN_UNIVERS,
    )

    documents = _documents()

    products: List[Dict[str, Any]] = []

    read_documents = []

    unread_documents = []

    for path in documents:

        extension = path.suffix.lower()

        folder = _folder_hint(path)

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

    grouped: Dict[str, Any] = {}

    for product in products:

        univers = (
            product.get("univers")
            or UNKNOWN_UNIVERS
        )

        supplier = product.get("supplier") or NA

        family = product.get("family") or NA

        color = product.get("color") or NA

        univers_node = grouped.setdefault(
            univers,
            {
                "univers": univers,
                "count": 0,
                "suppliers": {},
            },
        )

        univers_node["count"] += 1

        supplier_node = univers_node[
            "suppliers"
        ].setdefault(
            supplier,
            {
                "supplier": supplier,
                "count": 0,
                "documents": [],
                "families": {},
            },
        )

        supplier_node["count"] += 1

        if product["document"] not in [
            entry["name"]
            for entry in supplier_node["documents"]
        ]:

            supplier_node["documents"].append(
                {
                    "name": product["document"],
                    "path": product["document_path"],
                }
            )

        family_node = supplier_node[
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
            key=lambda item: str(
                item.get(key, "")
            ).lower(),
        )

    universes = []

    for univers_node in sorted_values(
        grouped, "univers"
    ):

        suppliers = []

        for supplier_node in sorted_values(
            univers_node["suppliers"], "supplier"
        ):

            families = []

            for family_node in sorted_values(
                supplier_node["families"], "family"
            ):

                types = []

                for type_node in sorted_values(
                    family_node["types"], "color"
                ):

                    type_node["products"].sort(
                        key=lambda item: str(
                            item.get("name", "")
                        ).lower()
                    )

                    types.append(type_node)

                family_node["types"] = types

                families.append(family_node)

            supplier_node["families"] = families

            suppliers.append(supplier_node)

        univers_node["suppliers"] = suppliers

        universes.append(univers_node)

    return {
        "universes": universes,
        "products": len(products),
        "documents": read_documents,
        "documents_non_lus": unread_documents,
        "note": (
            "Un champ absent vaut 'n/c'. L'univers est "
            "deduit des produits du document ; le "
            "fournisseur est lu dans son en-tete. A defaut, "
            "ils sont marques plutot qu'inventes."
        ),
    }
