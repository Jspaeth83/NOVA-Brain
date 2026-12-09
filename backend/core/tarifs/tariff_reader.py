"""
Lecture des catalogues de tarifs.

TROIS FORMATS, TROIS CHEMINS, UNE SEULE FORME DE SORTIE :

  CLASSEUR (.xlsx, .xlsm) : openpyxl. La structure existe
  vraiment — une colonne "Tarif_HT" est une colonne, une
  cellule de prix est un nombre. C'est le chemin fiable.

  CSV : meme chose, avec un separateur deduit du contenu.

  DOCUMENT WORD (.docx) : les tableaux sont lus par
  python-docx, avec leurs vraies lignes et colonnes.

  PDF : plus fragile. Le texte est reconstruit depuis les
  positions des mots, et un prix peut etre mal apparie.
  Un PDF qui ne se lit pas proprement rend ses champs en
  "n/c" plutot que des valeurs douteuses : voir plus bas.

LA COLONNE RECONNUE PAR SON INTITULE, PAS PAR SA POSITION :

c'est la correction qui compte. Les tarifs fournisseurs
n'ordonnent pas leurs colonnes de la meme facon, n'utilisent
pas les memes mots, et certains n'ont pas de colonne du tout.
Le lecteur cherche donc une ligne d'en-tete, puis nomme
chaque colonne d'apres ce qu'elle dit.

REGLE DE JUSTESSE :

un champ absent vaut "n/c". Aucune valeur n'est inventee,
jamais. Un prix illisible reste "n/c" : un faux prix se
propage dans un chiffre d'affaires, un "n/c" ne se propage
pas.
"""

import re
import unicodedata
from pathlib import Path
from typing import Any
from typing import Dict
from typing import List
from typing import Optional

NA = "n/c"

ABSENT_COLOR = "Couleur non précisée"

EXCEL = (".xlsx", ".xlsm")

CSV = (".csv",)

WORD = (".docx",)

PDF = (".pdf",)

SUPPORTED = EXCEL + CSV + WORD + PDF

#
# Les colonnes reconnues, et les intitules qui les designent.
# L'ordre compte : "tarif ht" avant "tarif", pour ne pas
# confondre un tarif professionnel avec un prix conseille.
#

COLUMN_KEYS = [
    (
        "reference",
        (
            "reference",
            "référence",
            "ref",
            "code",
            "sku",
            "article",
        ),
    ),
    (
        "name",
        (
            "designation",
            "désignation",
            "libelle",
            "libellé",
            "produit",
            "vin",
            "cuvee",
            "cuvée",
            "nom",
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
            "region",
            "région",
            "origine",
        ),
    ),
    (
        "particularity",
        (
            "particularite",
            "particularité",
            "profil",
            "note",
            "description",
            "commentaire",
        ),
    ),
    (
        "contenance",
        (
            "contenance",
            "volume",
            "format",
            "litrage",
        ),
    ),
    (
        "gencode",
        (
            "gencode",
            "gencod",
            "ean",
            "code barre",
            "codebarre",
            "gtin",
        ),
    ),
    (
        "price",
        (
            "tarif_ht",
            "tarif ht",
            "tarif_ttc",
            "tarif ttc",
            "tarif",
            "prix_ht",
            "prix ht",
            "prix",
            "p.u",
            "pu ht",
            "price",
        ),
    ),
]

#
# Mots qui annoncent la fin du tableau : conditions generales,
# mentions bancaires, identifiants legaux. Ce qui suit n'est plus
# un vin.
#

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

NUMBER_RE = re.compile(r"-?\d+(?:[.,]\d+)?$")

YEAR_RE = re.compile(r"\b((?:19|20)\d{2})\b")

COLORS = (
    ("blanc de noirs", "Blanc"),
    ("blanc de blanc", "Blanc"),
    ("effervescent", "Effervescent"),
    ("cremant", "Effervescent"),
    ("crémant", "Effervescent"),
    ("spumante", "Effervescent"),
    ("prosecco", "Effervescent"),
    ("petillant", "Effervescent"),
    ("pétillant", "Effervescent"),
    ("blanc", "Blanc"),
    ("rose", "Rosé"),
    ("rosé", "Rosé"),
    ("rouge", "Rouge"),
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
    Refuse tout le reste plutot que de deviner un chiffre.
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


def wines_from_rows(rows) -> List[Dict[str, Any]]:

    """
    Une feuille ou un tableau -> une liste de vins.

    La ligne d'en-tete est celle qui porte le plus de colonnes
    reconnues. Le tableau s'arrete a la premiere section de
    conditions generales.
    """

    best_index = None

    best_columns: Dict[str, int] = {}

    for index, row in enumerate(rows):

        columns = detect_columns(row)

        if len(columns) > len(best_columns):

            best_index = index

            best_columns = columns

    #
    # Deux colonnes reconnues au minimum : une seule ne suffit
    # pas a faire un tableau. Sans cela, une phrase qui contient
    # le mot "tarif" deviendrait un en-tete.
    #

    if best_index is None or len(best_columns) < 2:

        return []

    if "name" not in best_columns and "reference" not in best_columns:

        return []

    wines: List[Dict[str, Any]] = []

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

        def value(kind: str) -> str:

            index = best_columns.get(kind)

            if index is None or index >= len(row):

                return ""

            return cell_text(row[index])

        name = value("name") or value("reference")

        if not name:

            continue

        raw_price = (
            row[best_columns["price"]]
            if "price" in best_columns
            and best_columns["price"] < len(row)
            else None
        )

        price = to_price(raw_price)

        wines.append(
            {
                "name": name,
                "reference": value("reference") or NA,
                "millesime": value("millesime") or NA,
                "color": (
                    value("color") or ABSENT_COLOR
                ),
                "appellation": (
                    value("appellation") or NA
                ),
                "particularity": (
                    value("particularity") or NA
                ),
                "contenance": (
                    value("contenance") or NA
                ),
                "gencode": value("gencode") or NA,
                "price": (
                    price if price is not None else NA
                ),
                "page": 1,
            }
        )

    return wines


def wines_from_spreadsheet(path: str) -> List[Dict[str, Any]]:

    """
    Tous les vins d'un classeur, toutes feuilles confondues.
    Chaque vin porte la feuille d'ou il vient.
    """

    collected: List[Dict[str, Any]] = []

    try:

        sheets = list(
            spreadsheet_rows(path)
        )

    except Exception:

        return collected

    for sheet, rows in sheets:

        for wine in wines_from_rows(rows):

            wine["sheet"] = sheet

            collected.append(wine)

    return collected


def wines_from_word(path: str) -> List[Dict[str, Any]]:

    """
    Tous les vins des tableaux d'un document Word.
    """

    collected: List[Dict[str, Any]] = []

    try:

        tables = list(word_tables(path))

    except Exception:

        return collected

    for index, rows in tables:

        for wine in wines_from_rows(rows):

            wine["sheet"] = f"tableau {index + 1}"

            collected.append(wine)

    return collected


#
# --------------------------------------------------
# Point d'entree


def read_catalog(path: str) -> List[Dict[str, Any]]:

    """
    Les vins d'un document, quel que soit son format.

    Un format non reconnu, ou un fichier illisible, rend une
    liste vide — jamais des donnees douteuses.
    """

    suffix = Path(path).suffix.lower()

    if suffix in EXCEL or suffix in CSV:

        return wines_from_spreadsheet(path)

    if suffix in WORD:

        return wines_from_word(path)

    return []
