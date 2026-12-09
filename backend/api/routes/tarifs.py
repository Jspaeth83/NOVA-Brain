"""
Route /tarifs : les catalogues fournisseurs.

CE QU'ELLE SERT :

une liste de PRODUITS — bieres, vins, spiritueux, sans alcool,
soft — chaque produit rattache a son univers, puis a son
fournisseur, puis a sa famille, puis a son type. Chaque produit
porte le DOCUMENT D'OU IL VIENT, pour que l'interface ouvre le
bon tarif d'un clic via /open.

L'ORDRE DE GROUPEMENT EST CELUI DEMANDE :

  univers (Bieres, Vins, Spiritueux, Sans alcool, Soft)
    -> fournisseur (lu dans l'en-tete du tarif)
      -> famille ("ENERGY DRINK", un rayon, une region)
        -> type (couleur, marque)

LES CORRECTIONS DE L'UTILISATEUR S'APPLIQUENT AVANT LE GROUPEMENT.

Aucun lecteur ne peut deviner l'univers d'un document qui ne le
dit nulle part : un tarif de vins peut n'annoncer que des
cepages, et un tarif dont l'en-tete est un logo en image n'a
aucun fournisseur lisible. Inventer une regle pour ces cas
classerait d'autres fichiers de travers.

L'utilisateur corrige donc lui-meme, par le menu, et le logiciel
s'en souvient : les corrections sont rangees dans la
configuration de NOVA (backend/core/tarifs/classement.py), sous
une cle stable — nom du document + nom du produit — pour qu'un
reimport du meme tarif garde la correction.

UNE CORRECTION NE TOUCHE JAMAIS UN CHIFFRE :

elle deplace un classement. Le prix, les droits et la TVA d'un
produit restent ceux que le tarif declare.

POURQUOI LES PDF NE SONT PAS LUS, ET C'EST DELIBERE :

un PDF ne range rien : ses colonnes doivent etre deduites de la
position des mots. Sur des PDF mis en page, un prix se lit alors
au mauvais sens — un palier de volume pris pour le tarif de
base, ou un prix public pris pour le tarif professionnel. Un
prix faux se propage dans un chiffre d'affaires ; un "n/c" ne se
propage pas. Les PDF sont donc listes dans "documents_non_lus",
avec leur chemin, ouvrables d'un clic.

CE QUE LA ROUTE NE FAIT PAS :

elle n'invente aucune valeur. Un champ absent vaut "n/c".
"""

from pathlib import Path
from typing import Any
from typing import Dict
from typing import List

from fastapi import APIRouter
from pydantic import BaseModel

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


def _collect():

    """
    Les produits de tous les documents, corrections appliquees.
    """

    from backend.core.tarifs.tariff_reader import (
        read_catalog,
        UNKNOWN_UNIVERS,
    )

    from backend.core.tarifs.classement import (
        Classement,
    )

    products: List[Dict[str, Any]] = []

    read_documents = []

    unread_documents = []

    for path in _documents():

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

            #
            # La correction de l'utilisateur passe AVANT le
            # groupement : elle remplace l'univers ou le
            # fournisseur deduits. Elle ne touche a aucun prix.
            #

            item = Classement.apply_to(item)

            products.append(item)

    return (
        products,
        read_documents,
        unread_documents,
        UNKNOWN_UNIVERS,
    )


def _group(products, unknown: str):

    grouped: Dict[str, Any] = {}

    for product in products:

        univers = product.get("univers") or unknown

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

    return universes


def _supplier_choices(products) -> List[str]:

    names = {
        product.get("supplier")
        for product in products
        if product.get("supplier")
    }

    return sorted(names)


def _universe_choices() -> List[str]:

    from backend.core.tarifs.tariff_reader import (
        UNIVERS,
    )

    return list(UNIVERS)


@router.get("/tarifs")
def get_tarifs():

    """
    Tous les produits des catalogues, groupes par univers, puis
    par fournisseur, puis par famille, puis par type.
    """

    from backend.core.tarifs.classement import (
        Classement,
    )

    (
        products,
        read_documents,
        unread_documents,
        unknown,
    ) = _collect()

    return {
        "universes": _group(products, unknown),
        "products": len(products),
        "documents": read_documents,
        "documents_non_lus": unread_documents,
        "choices": {
            "universes": _universe_choices(),
            "suppliers": _supplier_choices(products),
        },
        "corrections": Classement.state(),
        "note": (
            "Un champ absent vaut 'n/c'. L'univers est "
            "deduit des produits du document ; le "
            "fournisseur est lu dans son en-tete. Un "
            "classement se corrige par POST /tarifs/classer."
        ),
    }


class ClassementPayload(BaseModel):

    document: str

    name: str

    univers: str = ""

    supplier: str = ""

    family: str = ""

    color: str = ""


@router.post("/tarifs/classer")
def post_classer(payload: ClassementPayload):

    """
    Deplace un produit : il change d'univers ou de fournisseur,
    et NOVA s'en souvient pour les analyses suivantes.

    Le prix, les droits et la TVA du produit ne sont pas touches :
    une correction de classement ne modifie aucun chiffre.
    """

    from backend.core.tarifs.classement import (
        Classement,
    )

    if not payload.document or not payload.name:

        return {
            "success": False,
            "message": (
                "Un document et un produit sont "
                "necessaires pour corriger un "
                "classement."
            ),
        }

    entry = Classement.set(
        payload.document,
        payload.name,
        univers=payload.univers,
        supplier=payload.supplier,
        family=payload.family,
        color=payload.color,
    )

    return {
        "success": True,
        "key": Classement.key_for(
            payload.document,
            payload.name,
        ),
        "correction": entry,
        "state": Classement.state(),
        "message": (
            "Classement enregistre. Il s'appliquera "
            "a la prochaine lecture des tarifs."
            if entry
            else "Correction retiree."
        ),
    }


class OubliPayload(BaseModel):

    document: str

    name: str


@router.post("/tarifs/oublier")
def post_oublier(payload: OubliPayload):

    """Retire une correction : le classement redevient celui du document."""

    from backend.core.tarifs.classement import (
        Classement,
    )

    Classement.forget(payload.document, payload.name)

    return {
        "success": True,
        "state": Classement.state(),
        "message": "Correction retiree.",
    }
