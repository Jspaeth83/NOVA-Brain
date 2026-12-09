"""
Lecture des catalogues de tarifs.

QUATRE FORMATS, TROIS CHEMINS, UNE SEULE FORME DE SORTIE :

  CLASSEUR (.xlsx, .xlsm) : openpyxl. La structure existe
  vraiment — une colonne "Tarif_HT" est une colonne, une
  cellule de prix est un nombre. C'est le chemin fiable.

  CSV : meme chose, avec un separateur deduit du contenu.

  DOCUMENT WORD (.docx) : les tableaux sont lus par
  python-docx, avec leurs vraies lignes et colonnes.

  PDF TABULAIRE (.pdf) : lu par geometrie, mais SEULEMENT
  quand la page porte une ligne d'en-tete ET des colonnes de
  prix regulieres, avec un vin par ligne. C'est le cas d'un
  PDF fabrique depuis un tableur.

CE QUE LE LECTEUR PDF REFUSE, ET POURQUOI :

un PDF mis en page par un graphiste n'a pas cette regularite :
cellules sur plusieurs lignes, un vin a cinq paliers de prix,
colonnes qui ne coincident pas d'une page a l'autre. Sur trois
tels fichiers, cinq approches ont ete essayees, et toutes ont
attribue des prix au mauvais vin : un palier de volume pris
pour le prix, ou un prix public pris pour le tarif pro.

Un prix faux se propage dans un chiffre d'affaires. Un "n/c"
ne se propage pas. Le lecteur PDF n'accepte donc une page que
si sa structure est celle d'un tableau, et rend une liste vide
sinon — le document apparait alors dans "documents_non_lus",
avec son lien.

REGLE DE JUSTESSE :

un champ absent vaut "n/c". Aucune valeur n'est inventee,
jamais.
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

# Le prix, ou qu'il soit dans le mot : "5,50", "€5.50", "5.50€".
PDF_PRICE_RE = re.compile(r"^€?\d+[.,]\d{2}€?$")

# Une page de PDF n'est lue que si elle annonce un tableau.
PDF_HEADER_RE = re.compile(
    r"tarif|prix|millesime|millésime|reference|référence"
    r"|designation|désignation",
    re.IGNORECASE,
)

CONTENANCE_RE = re.compile(
    r"\b(\d+(?:[.,]\d+)?)\s*(cl|ml|l)\b",
    re.IGNORECASE,
)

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

MENTIONS = (
    (r"\bA\.?O\.?P\.?\b", "AOP"),
    (r"\bA\.?O\.?C\.?\b", "AOC"),
    (r"\bI\.?G\.?P\.?\b", "IGP"),
    (r"VIN\s+DE\s+PAYS", "IGP"),
    (r"VIN\s+DE\s+FRANCE", "Vin de France"),
    (r"\bD\.?O\.?C\.?\b", "AOC"),
)

REGIONS = (
    ("chateauneuf", "Châteauneuf-du-Pape"),
    ("cotes du rhone", "Côtes du Rhône"),
    ("languedoc", "Languedoc"),
    ("herault", "Pays d'Hérault"),
    ("pays d oc", "Pays d'Oc"),
    ("bordeaux", "Bordeaux"),
    ("prosecco", "Prosecco"),
    ("mediterranee", "Méditerranée"),
    ("vin de france", "Vin de France"),
    ("alsace", "Alsace"),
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
# Lecture des PDF tabulaires


def pdf_price(word_text: str) -> Optional[float]:

    stripped = str(word_text or "").strip()

    if not PDF_PRICE_RE.match(stripped):

        return None

    match = re.search(r"\d+[.,]\d{2}", stripped)

    if not match:

        return None

    try:

        return round(
            float(match.group(0).replace(",", ".")), 2
        )

    except ValueError:

        return None


def _pdf_rows(words, tolerance: float = 4.0):

    rows = []

    for word in sorted(
        words, key=lambda w: (w["page"], w["top"], w["x0"])
    ):

        if (
            rows
            and rows[-1]["page"] == word["page"]
            and abs(rows[-1]["top"] - word["top"]) <= tolerance
        ):

            rows[-1]["words"].append(word)

            continue

        rows.append(
            {
                "page": word["page"],
                "top": word["top"],
                "words": [word],
            }
        )

    for row in rows:

        row["words"].sort(key=lambda w: w["x0"])

        row["text"] = " ".join(
            w["text"] for w in row["words"]
        )

    return rows


def _pdf_page_wines(rows, number: int):

    """
    Les vins d'une page de PDF, ou une liste vide.

    La page n'est acceptee que si elle porte une ligne d'en-tete
    ET des colonnes de prix regulieres. Sans ces deux signes, sa
    structure n'est pas celle d'un tableau de tarif, et rien n'en
    sort.
    """

    header = None

    for row in rows:

        if PDF_HEADER_RE.search(row["text"]):

            header = row

            break

    if header is None:

        return []

    columns: List[float] = []

    for row in rows:

        for word in row["words"]:

            if pdf_price(word["text"]) is None:

                continue

            if any(
                abs(word["x0"] - column) <= 12
                for column in columns
            ):

                continue

            columns.append(word["x0"])

    if not columns:

        return []

    price_column = max(columns)

    name_column = None

    for word in header["words"]:

        if pdf_price(word["text"]) is not None:

            continue

        if word["x0"] < price_column - 40:

            name_column = word["x0"]

            break

    if name_column is None:

        return []

    found: List[Dict[str, Any]] = []

    started = False

    for row in rows:

        if row is header:

            started = True

            continue

        if not started:

            continue

        prices = [
            pdf_price(word["text"])
            for word in row["words"]
            if abs(word["x0"] - price_column) <= 14
            and pdf_price(word["text"]) is not None
        ]

        if not prices:

            continue

        name = " ".join(
            word["text"]
            for word in row["words"]
            if word["x0"] < price_column - 40
            and pdf_price(word["text"]) is None
        ).strip()

        #
        # Trois caracteres au minimum : sans cela, une cellule
        # vide ou un reste de filet devient un "vin".
        #

        if len(name) < 3:

            continue

        full = row["text"]

        found.append(
            {
                "name": name,
                "reference": NA,
                "millesime": detect_millesimes(full),
                "color": detect_color(full),
                "appellation": detect_region(full),
                "particularity": NA,
                "contenance": detect_contenance(full),
                "gencode": detect_gencode(full),
                "price": prices[0],
                "page": number,
            }
        )

    return found


def detect_mention(text: str) -> str:

    for pattern, label in MENTIONS:

        if re.search(pattern, text, re.IGNORECASE):

            return label

    return NA


def detect_color(text: str) -> str:

    low = fold(text)

    for needle, label in COLORS:

        if needle in low:

            return label

    return ABSENT_COLOR


def detect_region(text: str) -> str:

    low = fold(text)

    for needle, label in REGIONS:

        if needle in low:

            return label

    return NA


def detect_gencode(text: str) -> str:

    codes = re.findall(r"\b(\d{13})\b", text)

    if not codes:

        return NA

    return codes[0]


def detect_millesimes(text: str) -> str:

    low = fold(text)

    if "non millesimee" in low:

        return "Non millésimé"

    if re.search(r"\bNM\b", text):

        return "Non millésimé"

    years = YEAR_RE.findall(text)

    if not years:

        return NA

    return "/".join(sorted(set(years)))


def detect_contenance(text: str) -> str:

    match = CONTENANCE_RE.search(text)

    if not match:

        return NA

    return (
        f"{match.group(1).replace(',', '.')} "
        f"{match.group(2).lower()}"
    )


def wines_from_pdf(path: str) -> List[Dict[str, Any]]:

    """
    Les vins d'un PDF tabulaire.

    Une liste vide n'est pas un echec : c'est le refus assume
    d'un document dont la structure ne se lit pas de facon sure.
    """

    collected: List[Dict[str, Any]] = []

    try:

        import pdfplumber

    except ImportError:

        return collected

    try:

        with pdfplumber.open(path) as pdf:

            for number, page in enumerate(pdf.pages, 1):

                words = [
                    {
                        "page": number,
                        "top": round(w["top"], 1),
                        "x0": round(w["x0"], 1),
                        "text": w["text"],
                    }
                    for w in page.extract_words()
                ]

                if not words:

                    continue

                for wine in _pdf_page_wines(
                    _pdf_rows(words), number
                ):

                    wine["sheet"] = ""

                    wine["mention"] = detect_mention(
                        wine["appellation"]
                        + " "
                        + wine["name"]
                    )

                    collected.append(wine)

    except Exception:

        return collected

    return collected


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
                "mention": NA,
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

    if suffix in PDF:

        return wines_from_pdf(path)

    return []
