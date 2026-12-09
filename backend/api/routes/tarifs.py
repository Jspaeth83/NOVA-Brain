"""
Route /tarifs : les catalogues fournisseurs.

CE QU'ELLE SERT :

une liste de vins, chaque vin rattache a son fournisseur, a
son appellation, a sa mention (AOC/IGP/Vin de France), a sa
couleur, a son millesime, et a son prix quand il est lisible.

Chaque vin porte le DOCUMENT D'OU IL VIENT, avec son chemin,
pour que l'interface ouvre le bon tarif d'un clic via /open.

POURQUOI LES PDF NE SONT PAS LUS, ET C'EST DELIBERE :

le lecteur de tarifs ne lit que les documents dont la structure
existe vraiment dans le fichier : classeurs Excel, CSV, et
tableaux Word. Word et Excel rangent leurs lignes et leurs
colonnes ; il n'y a rien a reconstruire.

Un PDF, lui, ne range rien : ses colonnes doivent etre
deduites de la position des mots. Sur des PDF mis en page, un
prix se lit alors au mauvais sens — un palier de volume pris
pour le tarif de base, ou un prix public TTC pris pour le
tarif professionnel. C'est precisement ce qui s'est produit
sur les tarifs Brotte, Ducrot et Ethic Drinks.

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
# liste, pas lu. Voir l'explication en tete de fichier.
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


def _supplier_of(path: Path) -> str:

    """
    Le fournisseur d'un document, deduit de son emplacement.

    NOVA range les import par fournisseur : le dossier parent
    le plus proche qui n'est pas un dossier de classement
    generique porte son nom. A defaut, le nom du fichier,
    debarrasse de son extension.
    """

    generic = {
        "documents",
        "document",
        "imports",
        "import",
        "tarifs",
        "tarif",
        "suppliers",
        "supplier",
        "fournisseurs",
        "divers",
        "archives",
    }

    root = Workspace.current().documents()

    try:

        relative = path.relative_to(root)

    except ValueError:

        relative = Path(path.name)

    for part in reversed(relative.parts[:-1]):

        if part.strip().lower() not in generic:

            return part.strip()

    #
    # Pas de dossier parlant : le nom du fichier, sans son
    # extension ni le mot "tarif".
    #

    name = path.stem.strip()

    for word in (
        "Tarif",
        "TARIF",
        "Tarifs",
        "TARIFS",
        "tarif",
        "tarifs",
    ):

        name = name.replace(word, " ")

    name = " ".join(name.split())

    return name or path.stem.strip()


@router.get("/tarifs")
def get_tarifs():

    """
    Tous les vins des catalogues, groupes par fournisseur.
    """

    from backend.core.tarifs.tariff_reader import (
        read_catalog,
    )

    documents = _documents()

    wines: List[Dict[str, Any]] = []

    read_documents = []

    unread_documents = []

    for path in documents:

        supplier = _supplier_of(path)

        extension = path.suffix.lower()

        #
        # Un PDF n'est pas lu : il est liste, avec son lien. La
        # raison est en tete de fichier.
        #

        if extension in LISTED:

            unread_documents.append(
                {
                    "name": path.name,
                    "path": str(path),
                    "supplier": supplier,
                    "reason": (
                        "Tarif au format PDF : NOVA ne "
                        "reconstruit pas ses colonnes, pour "
                        "ne pas lire un prix au mauvais "
                        "sens. Ouvrez-le d'un clic."
                    ),
                }
            )

            continue

        found = []

        try:

            found = read_catalog(str(path))

        except Exception as error:

            found = []

            unread_documents.append(
                {
                    "name": path.name,
                    "path": str(path),
                    "supplier": supplier,
                    "reason": type(error).__name__,
                }
            )

            continue

        if not found:

            unread_documents.append(
                {
                    "name": path.name,
                    "path": str(path),
                    "supplier": supplier,
                    "reason": (
                        "Aucun tableau de tarif "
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
                "wines": len(found),
            }
        )

        for wine in found:

            wine = dict(wine)

            wine["supplier"] = supplier

            wine["document"] = path.name

            wine["document_path"] = str(path)

            wines.append(wine)

    #
    # Groupement par fournisseur, puis par appellation, puis
    # par mention, puis par couleur : c'est l'ordre demande.
    #

    grouped: Dict[str, Any] = {}

    for wine in wines:

        supplier = wine.get("supplier") or NA

        appellation = wine.get("appellation") or NA

        mention = wine.get("mention") or NA

        color = wine.get("color") or NA

        supplier_node = grouped.setdefault(
            supplier,
            {
                "supplier": supplier,
                "count": 0,
                "documents": [],
                "appellations": {},
            },
        )

        supplier_node["count"] += 1

        if wine["document"] not in [
            item["name"]
            for item in supplier_node["documents"]
        ]:

            supplier_node["documents"].append(
                {
                    "name": wine["document"],
                    "path": wine["document_path"],
                }
            )

        appellation_node = supplier_node[
            "appellations"
        ].setdefault(
            appellation,
            {
                "appellation": appellation,
                "count": 0,
                "mentions": {},
            },
        )

        appellation_node["count"] += 1

        mention_node = appellation_node[
            "mentions"
        ].setdefault(
            mention,
            {
                "mention": mention,
                "count": 0,
                "colors": {},
            },
        )

        mention_node["count"] += 1

        color_node = mention_node[
            "colors"
        ].setdefault(
            color,
            {
                "color": color,
                "count": 0,
                "wines": [],
            },
        )

        color_node["count"] += 1

        color_node["wines"].append(wine)

    def to_list(node: Dict[str, Any]) -> List[Any]:

        return sorted(
            node.values(),
            key=lambda item: item.get(
                "appellation", ""
            ).lower(),
        )

    suppliers = []

    for node in sorted(
        grouped.values(),
        key=lambda item: item["supplier"].lower(),
    ):

        appellations = []

        for appellation in to_list(node["appellations"]):

            mentions = []

            for mention in to_list(
                appellation["mentions"]
            ):

                colors = []

                for color in to_list(
                    mention["colors"]
                ):

                    color["wines"].sort(
                        key=lambda item: (
                            str(item.get("name", "")).lower()
                        )
                    )

                    colors.append(color)

                mention["colors"] = colors

                mentions.append(mention)

            appellation["mentions"] = mentions

            appellations.append(appellation)

        node["appellations"] = appellations

        suppliers.append(node)

    return {
        "suppliers": suppliers,
        "wines": len(wines),
        "documents": read_documents,
        "documents_non_lus": unread_documents,
        "note": (
            "Un champ absent vaut 'n/c'. Les tarifs PDF "
            "ne sont pas lus : NOVA ne reconstruit pas "
            "leurs colonnes, pour ne jamais afficher un "
            "prix pris au mauvais sens. Ouvrez-les "
            "depuis leur lien."
        ),
    }
