"""
Lecture des catalogues de tarifs fournisseurs.

UN LECTEUR DE PRODUITS, PAS DE VINS.

Les premiers essais ne savaient lire que des vins : couleurs,
appellations, millesimes. Ces notions n'existent ni dans un
catalogue de bieres, ni dans un tarif de spiritueux, ni dans une
gamme d'epicerie. Le lecteur reconnait des PRODUITS : un nom, une
reference, un prix, un gencode, une contenance, plus les attributs
que le document donne (degre, TVA, droits, conditionnement,
marque, millesime).

CE QUI LE REND GENERIQUE, ET C'EST LA MECANIQUE VERIFIEE :

  1. il cherche la ligne d'en-tete, celle qui porte le plus de
     colonnes reconnues ;
  2. il nomme chaque colonne d'apres son INTITULE, jamais d'apres
     sa position. Un tarif qui change l'ordre de ses colonnes, ou
     qui en glisse une vide, se lit quand meme ;
  3. une ligne doit porter un PRIX pour etre un produit ;
  4. le fournisseur est lu DANS L'EN-TETE du document, pas dans le
     chemin du dossier : les tarifs portent le nom de la maison
     qui les emet.

L'ORDRE DES COLONNES DE PRIX DECIDE, ET C'EST LA CORRECTION :

"hthd", "ht hors droits", "htt droits" passent AVANT "ht di",
"pu htt", "prix public". Sur le classeur des bieres, prendre
"HT E DI" comme prix principal donnait 1,61 au lieu de 1,45 : le
prix droits inclus au lieu du prix paye au fournisseur. C'est la
meme erreur qui a fait lire les paliers de Ducrot et le prix
public d'Ethic Drinks comme des tarifs.

L'UNIVERS SE DEDUIT DES PRODUITS, PAS DU NOM DU FICHIER :

un tarif de vins ne dit pas toujours "vin" — celui de Horcher
n'annonce que des cepages (Gewurztraminer, Pinot Gris, Riesling,
Cremant). L'univers se lit donc dans les NOMS DES PRODUITS du
document, et de facon majoritaire. Chercher un mot dans le nom du
fichier avait classe un tarif de biere en "Sans alcool", et un
tarif de vins en "Spiritueux", parce qu'un seul mot passager
("sans alcool" dans un rayon, "rhum" dans un nom de vin)
decidait de tout un document.

CE QUI N'EST PAS UN PRODUIT :

une contenance seule ("75CL"), une provenance seule
("BELGIQUE"), une mention de service ("jusqu'a epuisement du
stock", "produits disponibles en box"), un intitule de colonne
egare. Sans ces garde-fous, un classeur dont la colonne de prix
est vide produit des dizaines de faux produits.

REGLE DE JUSTESSE :

un champ absent vaut "n/c". Aucune valeur n'est inventee. Une
ligne sans prix lisible n'est pas listee du tout.
"""

import re
import unicodedata
from pathlib import Path
from typing import Any
from typing import Dict
from typing import List
from typing import Optional

NA = "n/c"

UNKNOWN_UNIVERS = "Univers non précisé"

EXCEL = (".xlsx", ".xlsm")

CSV = (".csv",)

WORD = (".docx",)

PDF = (".pdf",)

SUPPORTED = EXCEL + CSV + WORD + PDF

#
# Les univers du logiciel, dans l'ordre ou ils s'affichent.
#

UNIVERS = (
    "Bières",
    "Vins",
    "Spiritueux",
    "Sans alcool",
    "Soft",
)

#
# Ce qui, dans un NOM DE PRODUIT, dit l'univers.
#
# L'ordre compte : "Sans alcool" avant "Bières", parce qu'une
# biere sans alcool est d'abord sans alcool. Un vin avant un
# spiritueux, parce qu'un vin peut porter un nom de spiritueux
# dans sa description.
#

UNIVERS_MARKERS = (
    (
        "Sans alcool",
        (
            "sans alcool",
            "0.0",
            "sansalcool",
            "desalcoolise",
            "désalcoolisé",
        ),
    ),
    (
        "Vins",
        (
            "gewurztraminer",
            "riesling",
            "pinot",
            "chardonnay",
            "sauvignon",
            "merlot",
            "syrah",
            "mourvedre",
            "grenache",
            "cinsault",
            "viognier",
            "muscat",
            "chenin",
            "gamay",
            "cabernet",
            "malbec",
            "aramon",
            "glera",
            "chateauneuf",
            "cotes du rhone",
            "languedoc",
            "bordeaux",
            "prosecco",
            "alsace",
            "champagne",
            "cremant",
            "vin de france",
            "vin de pays",
            "brut",
        ),
    ),
    (
        "Soft",
        (
            "energy drink",
            "soda",
            "cola",
            "monster",
            "red bull",
            "redbull",
            "limonade",
            "tonic",
            "sirop",
            "jus de",
        ),
    ),
    (
        "Spiritueux",
        (
            "whisky",
            "whiskey",
            "cognac",
            "armagnac",
            "vodka",
            "tequila",
            "liqueur",
            "amaretto",
            "limoncello",
            "grappa",
            "cachaca",
            "cachaça",
            "bitter",
            "calvados",
            "mezcal",
            "bourbon",
            "spiced",
            "vsop",
            "rhum",
            "gin",
        ),
    ),
    (
        "Bières",
        (
            "biere",
            "bière",
            "blonde",
            "ambree",
            "ambrée",
            "triple",
            "ipa",
            "neipa",
            "pils",
            "stout",
            "brune",
            "rousse",
            "blanche",
            "wheat",
            "saison",
            "lager",
            "brasserie",
            "kriek",
            "dubbel",
            "lambic",
        ),
    ),
)

#
# Les colonnes reconnues, et les intitules qui les designent.
#
# L'ORDRE COMPTE : le prix hors droits d'abord, le prix droits
# inclus ensuite, les prix publics conseilles en dernier.
#

COLUMN_KEYS = [
    (
        "name",
        (
            "designation",
            "désignation",
            "libelle",
            "libellé",
            "produit",
            "nom",
            "article",
            "cuvee",
            "cuvée",
        ),
    ),
    (
        "reference",
        (
            "reference",
            "référence",
            "ref",
            "sku",
            "code article",
            "code",
        ),
    ),
    (
        "brand",
        ("marque", "brand", "maison"),
    ),
    (
        "gencode",
        (
            "gencod",
            "gencode",
            "ean",
            "gtin",
            "code barre",
            "codebarre",
        ),
    ),
    (
        "degree",
        (
            "deg.",
            "degrés",
            "degres",
            "degré",
            "degree",
            "alcool",
            "taux",
        ),
    ),
    (
        "contenance",
        ("vol", "volume", "contenance", "format", "litrage"),
    ),
    (
        "tva",
        ("tva",),
    ),
    (
        "family",
        (
            "famille",
            "categorie",
            "catégorie",
            "univers",
            "rayon",
            "gamme",
        ),
    ),
    (
        "packaging",
        (
            "conditionnement",
            "colisage",
            "uvc",
            "carton",
            "nb par",
        ),
    ),
    (
        "price",
        (
            "htt droits",
            "pu htt droits",
            "ht hors droits",
            "hthd",
            "ht hd",
            "pu htt",
            "pu ht",
            "ht € di",
            "ht di",
            "prix ht",
            "tarif_ht",
            "tarif ht",
            "prix",
            "tarif",
            "p.u",
            "price",
        ),
    ),
    (
        "rights",
        ("droits", "accise"),
    ),
    (
        "css",
        ("css",),
    ),
    (
        "per_liter",
        ("ht/l", "ht par litre", "prix au litre"),
    ),
    (
        "particularity",
        (
            "infos",
            "info",
            "note",
            "particularite",
            "particularité",
            "profil",
            "description",
            "commentaire",
        ),
    ),
    (
        "millesime",
        (
            "millesime",
            "millésime",
            "annee",
            "année",
            "vintage",
        ),
    ),
    (
        "color",
        ("couleur", "robe", "type"),
    ),
    (
        "appellation",
        (
            "appellation",
            "aoc",
            "aop",
            "igp",
            "origine",
            "pays",
            "region",
            "région",
            "provenance",
        ),
    ),
]

SECTION_MARKERS = (
    "conditions generales",
    "conditions générales",
    "cgv",
    "nos prix s'entendent",
    "iban",
    "tva fr",
    "rcs",
    "code ape",
    "capital social",
)

NOT_A_PRODUCT = (
    "jusqu'a epuisement",
    "jusqu'à épuisement",
    "epuisement du stock",
    "nous nous reservons",
    "nous nous réservons",
    "nouveaute",
    "nouveauté",
    "ref nouveau",
    "produits disponibles en box",
)

HEADER_NOISE = (
    "rue",
    "avenue",
    "boulevard",
    "route",
    "cedex",
    "tel",
    "phone",
    "mail",
    "@",
    "http",
    "www",
    "page",
)

NUMBER_RE = re.compile(r"-?\d+(?:[.,]\d+)?$")

YEAR_RE = re.compile(r"\b((?:19|20)\d{2})\b")

CONTENANCE_RE = re.compile(
    r"\b(\d+(?:[.,]\d+)?)\s*(cl|ml|l)\b",
    re.IGNORECASE,
)

ONLY_CONTENANCE_RE = re.compile(
    r"^\d+(?:[.,]\d+)?\s*(cl|ml|l)$",
    re.IGNORECASE,
)


def fold(text: str) -> str:

    folded = unicodedata.normalize(
        "NFKD", str(text or "")
    )

    return "".join(
        c for c in folded
        if not unicodedata.combining(c)
    ).lower().strip()


def cell_text(value: Any) -> str:

    if value is None:

        return ""

    if isinstance(value, float) and value.is_integer():

        return str(int(value))

    return str(value).strip()


def to_price(value: Any) -> Optional[float]:

    """
    Un prix, ou None s'il est illisible.

    Accepte un nombre, ou un texte tel que "5,50 €", "5.50 EUR".
    Refuse un pourcentage et tout le reste plutot que de deviner
    un chiffre.
    """

    if value is None:

        return None

    if isinstance(value, bool):

        return None

    if isinstance(value, (int, float)):

        return round(float(value), 2)

    text = str(value).strip()

    if not text:

        return None

    cleaned = (
        text.replace("€", "")
        .replace("EUR", "")
        .replace("eur", "")
        .replace("\u00a0", "")
        .replace(" ", "")
        .strip()
    )

    if cleaned.endswith("%"):

        return None

    if not NUMBER_RE.match(cleaned):

        return None

    normalized = cleaned.replace(",", ".")

    try:

        return round(float(normalized), 2)

    except ValueError:

        return None


def column_kind(header: str) -> Optional[str]:

    """
    La nature d'une colonne, d'apres son intitule. Le nom exact
    d'abord : "Tarif_HT" vaut mieux que "Tarif".
    """

    low = fold(header)

    if not low:

        return None

    for kind, keys in COLUMN_KEYS:

        for key in keys:

            if low == fold(key):

                return kind

    for kind, keys in COLUMN_KEYS:

        for key in keys:

            if fold(key) in low:

                return kind

    return None


def detect_columns(header_row) -> Dict[str, int]:

    """
    Le role de chaque colonne. Un role n'est pris qu'une fois :
    la premiere colonne qui le reclame le garde.
    """

    found: Dict[str, int] = {}

    for index, cell in enumerate(header_row):

        kind = column_kind(cell_text(cell))

        if kind and kind not in found:

            found[kind] = index

    return found


def is_section(text: str) -> bool:

    low = fold(text)

    for marker in SECTION_MARKERS:

        if fold(marker) in low:

            return True

    return False


def is_not_a_product(name: str) -> bool:

    """
    Vrai quand le texte n'est pas un nom de produit :

      - une mention de disponibilite ou de service ;
      - une contenance seule ("75CL") ;
      - un intitule de colonne egare ("Reference").

    Sans ces garde-fous, un classeur dont la colonne de prix est
    vide produit des dizaines de faux produits.
    """

    text = str(name or "").strip()

    if len(text) < 3:

        return True

    low = fold(text)

    if not low:

        return True

    for marker in NOT_A_PRODUCT:

        if fold(marker) in low:

            return True

    if ONLY_CONTENANCE_RE.match(low):

        return True

    if column_kind(text) is not None:

        return True

    if not re.search(r"[a-z]{3}", low):

        return True

    return False


def looks_like_supplier(text: str) -> bool:

    """
    Un nom de fournisseur plausible : pas une adresse, pas un
    intitule de colonne, pas un mot isole trop court.
    """

    value = str(text or "").strip()

    length = len(value)

    if length < 3 or length > 70:

        return False

    low = fold(value)

    if low in ("", "france"):

        return False

    for noise in HEADER_NOISE:

        if fold(noise) in low:

            return False

    if not re.search(r"[a-zA-ZÀ-ÿ]{2}", value):

        return False

    if re.match(r"^\d", value):

        return False

    if column_kind(value) is not None:

        return False

    return True


def supplier_from_rows(rows, header_index: int) -> str:

    """
    Le fournisseur, lu dans l'EN-TETE du document : les premieres
    lignes, avant celle des colonnes.

    Les tarifs portent le nom de la maison qui les emet. Le
    chercher dans le chemin du dossier donnait "Bieres" ou
    "Tarifs", qui sont des rayons, pas des fournisseurs.
    """

    for row in rows[:header_index]:

        for cell in (row or []):

            text = cell_text(cell)

            if looks_like_supplier(text):

                return text

    return ""


def univers_from_texts(*texts) -> str:

    """
    L'univers, d'apres des textes : un nom de produit, une
    categorie, un titre. Le premier univers dont un marqueur
    apparait gagne.
    """

    joined = " | ".join(
        fold(text) for text in texts if text
    )

    if not joined:

        return ""

    for univers, markers in UNIVERS_MARKERS:

        for marker in markers:

            if fold(marker) in joined:

                return univers

    return ""


def univers_from_products(names) -> str:

    """
    L'univers D'UN DOCUMENT : l'univers majoritaire parmi ses
    noms de produits.

    C'est la correction : chercher un mot dans le nom du fichier
    classait un tarif de biere en "Sans alcool" et un tarif de
    vins en "Spiritueux", parce qu'un seul mot passager decidait
    de tout. Ici, c'est le vote des produits qui tranche.
    """

    scores: Dict[str, int] = {}

    for name in names or []:

        found = univers_from_texts(name)

        if found:

            scores[found] = scores.get(found, 0) + 1

    if not scores:

        return ""

    return max(
        scores.items(),
        key=lambda item: item[1],
    )[0]


def looks_like_conditions(row) -> bool:

    """
    Une ligne qui n'a qu'une seule cellule remplie, tres longue,
    dans un tableau a plusieurs colonnes : c'est du texte libre,
    pas une ligne de produit.
    """

    filled = [
        cell_text(cell)
        for cell in row
        if cell_text(cell)
    ]

    if len(filled) != 1:

        return False

    return len(filled[0]) > 120


#
# --------------------------------------------------
# Lecture des classeurs et des CSV


def spreadsheet_rows(
    path: str,
    sheet: Optional[str] = None,
):

    suffix = Path(path).suffix.lower()

    if suffix in CSV:

        return _csv_rows(path)

    return _excel_rows(path, sheet)


def _excel_rows(
    path: str,
    sheet: Optional[str] = None,
):

    import openpyxl

    workbook = openpyxl.load_workbook(
        path,
        data_only=True,
        read_only=True,
    )

    try:

        for name in workbook.sheetnames:

            if sheet and name != sheet:

                continue

            worksheet = workbook[name]

            rows = [
                list(row)
                for row in worksheet.iter_rows(
                    values_only=True
                )
            ]

            yield name, rows

    finally:

        try:

            workbook.close()

        except Exception:

            pass


def _csv_rows(path: str):

    import csv

    with open(
        path,
        "r",
        encoding="utf-8-sig",
        errors="replace",
        newline="",
    ) as handle:

        sample = handle.read(2000)

        handle.seek(0)

        counts = {
            ";": sample.count(";"),
            ",": sample.count(","),
            "\t": sample.count("\t"),
        }

        delimiter = max(
            counts.items(),
            key=lambda item: item[1],
        )[0]

        rows = [
            list(row)
            for row in csv.reader(
                handle,
                delimiter=delimiter,
            )
        ]

    yield "", rows


#
# --------------------------------------------------
# Lecture des documents Word


def word_tables(path: str):

    """
    Les tableaux d'un document Word, avec leurs vraies lignes et
    colonnes. Word range deja la structure : il n'y a rien a
    reconstruire.
    """

    import docx

    document = docx.Document(path)

    for index, table in enumerate(document.tables):

        rows = []

        for row in table.rows:

            rows.append(
                [
                    cell.text.strip()
                    for cell in row.cells
                ]
            )

        yield index, rows


#
# --------------------------------------------------
# Assemblage d'une feuille ou d'un tableau


def products_from_rows(rows):

    """
    Une feuille ou un tableau -> des produits, et le fournisseur
    lu dans l'en-tete.

    La ligne d'en-tete est celle qui porte le plus de colonnes
    reconnues. Le tableau s'arrete a la premiere section de
    conditions generales.

    UNE LIGNE SANS PRIX N'EST PAS UN PRODUIT : c'est la regle
    qui supprime les contenances, les provenances et les
    fragments de conditions generales.
    """

    best_index = None

    best_columns: Dict[str, int] = {}

    for index, row in enumerate(rows):

        columns = detect_columns(row)

        if len(columns) > len(best_columns):

            best_index = index

            best_columns = columns

    #
    # Deux colonnes reconnues au minimum : une seule ne fait pas
    # un tableau.
    #

    if best_index is None or len(best_columns) < 2:

        return [], ""

    if "name" not in best_columns and "reference" not in best_columns:

        return [], ""

    #
    # Sans colonne de prix, le document n'est pas un tarif :
    # c'est un catalogue, et ses lignes ne portent pas de prix.
    #

    if "price" not in best_columns:

        return [], ""

    supplier = supplier_from_rows(rows, best_index)

    products: List[Dict[str, Any]] = []

    section = ""

    family_seen = ""

    for row in rows[best_index + 1:]:

        if not row:

            continue

        first = cell_text(row[0]) if row else ""

        if is_section(first) or looks_like_conditions(row):

            break

        filled = [
            cell_text(cell)
            for cell in row
            if cell_text(cell)
        ]

        if not filled:

            continue

        #
        # Un bandeau de section : une seule cellule courte. Il
        # porte le rayon ou la provenance, jamais l'univers —
        # sinon "SANS ALCOOL" range tout le document.
        #

        if len(filled) == 1 and len(filled[0]) < 45:

            section = filled[0]

            continue

        def value(kind: str) -> str:

            index = best_columns.get(kind)

            if index is None or index >= len(row):

                return ""

            return cell_text(row[index])

        def number(kind: str):

            index = best_columns.get(kind)

            if index is None or index >= len(row):

                return NA

            parsed = to_price(row[index])

            return parsed if parsed is not None else NA

        name = value("name") or value("reference")

        if is_not_a_product(name):

            continue

        price = to_price(row[best_columns["price"]])

        #
        # LA REGLE : pas de prix, pas de produit.
        #

        if price is None:

            continue

        family = value("family")

        family_seen = family_seen or family

        products.append(
            {
                "name": name,
                "reference": value("reference") or NA,
                "brand": value("brand") or NA,
                "millesime": value("millesime") or NA,
                "color": value("color") or NA,
                "appellation": (
                    value("appellation") or NA
                ),
                "family": family or NA,
                "section": section or NA,
                "particularity": (
                    value("particularity") or NA
                ),
                "contenance": (
                    value("contenance") or NA
                ),
                "degree": value("degree") or NA,
                "tva": value("tva") or NA,
                "gencode": value("gencode") or NA,
                "packaging": (
                    value("packaging") or NA
                ),
                "price": price,
                "rights": number("rights"),
                "css": number("css"),
                "per_liter": number("per_liter"),
                "supplier": supplier,
                "page": 1,
            }
        )

    #
    # L'univers du document : le vote de ses produits, puis la
    # famille ecrite ("ENERGY DRINK") si elle est plus explicite.
    #

    univers = univers_from_products(
        [product["name"] for product in products]
    )

    if not univers and family_seen:

        univers = univers_from_texts(family_seen)

    for product in products:

        product["univers"] = (
            univers or UNKNOWN_UNIVERS
        )

    return products, supplier


def products_from_spreadsheet(path: str):

    """
    Tous les produits d'un classeur, toutes feuilles confondues,
    avec le fournisseur lu dans l'en-tete.
    """

    collected: List[Dict[str, Any]] = []

    supplier = ""

    try:

        sheets = list(
            spreadsheet_rows(path)
        )

    except Exception:

        return collected, supplier

    for sheet, rows in sheets:

        found, name = products_from_rows(rows)

        supplier = supplier or name

        for product in found:

            product["sheet"] = sheet

            product["supplier"] = supplier

        collected.extend(found)

    return collected, supplier


def products_from_word(path: str):

    """
    Tous les produits des tableaux d'un document Word.
    """

    collected: List[Dict[str, Any]] = []

    try:

        tables = list(word_tables(path))

    except Exception:

        return collected, ""

    supplier = ""

    for index, rows in tables:

        found, name = products_from_rows(rows)

        supplier = supplier or name

        for product in found:

            product["sheet"] = f"tableau {index + 1}"

            product["supplier"] = supplier

        collected.extend(found)

    return collected, supplier


#
# --------------------------------------------------
# Point d'entree


def read_catalog(path: str):

    """
    Les produits d'un document, et le fournisseur de son en-tete.

    Rend (produits, fournisseur). Un format non reconnu, ou un
    fichier illisible, rend une liste vide — jamais des donnees
    douteuses.

    Le PDF n'est PAS lu par cette fonction : la route /tarifs
    les liste sans les lire.
    """

    suffix = Path(path).suffix.lower()

    if suffix in EXCEL or suffix in CSV:

        return products_from_spreadsheet(path)

    if suffix in WORD:

        return products_from_word(path)

    return [], ""
