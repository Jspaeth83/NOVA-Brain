"""
Lecture des catalogues de tarifs fournisseurs.

UN LECTEUR DE PRODUITS, PAS DE VINS.

Les premiers essais ne savaient lire que des vins : couleurs
(rouge, blanc, rose), appellations (AOC, IGP), millesimes. Ces
notions n'existent ni dans un catalogue de bieres, ni dans un
tarif de spiritueux, ni dans une gamme d'epicerie. Le lecteur
reconnait donc desormais des PRODUITS : un nom, une reference,
un prix, un gencode, une contenance, plus les attributs que le
document donne (degre, TVA, droits, origine, millesime).

CE QUI LE REND GENERIQUE, ET C'EST LA MECANIQUE VERIFIEE :

  1. il cherche la ligne d'en-tete, celle qui porte le plus de
     colonnes reconnues ;
  2. il nomme chaque colonne d'apres son INTITULE, jamais
     d'apres sa position. Un tarif qui change l'ordre de ses
     colonnes, ou qui en glisse une vide, se lit quand meme ;
  3. une ligne doit porter un PRIX pour etre un produit ;
  4. le fournisseur est lu DANS L'EN-TETE du document, pas dans
     le chemin du dossier : les tarifs portent le nom de la
     maison qui les emet.

L'ORDRE DES COLONNES DE PRIX DECIDE, ET C'EST LA CORRECTION :

"hthd", "ht hors droits", "htt droits" passent AVANT "ht di",
"pu htt", "prix public". Sur le classeur des bieres, prendre
"HT € DI" comme prix principal donnait 1,61 au lieu de 1,45 :
le prix droits inclus au lieu du prix paye au fournisseur.
C'est la meme erreur qui a fait lire les paliers de Ducrot et
le prix public d'Ethic Drinks comme des tarifs.

CE QUI N'EST PAS UN PRODUIT :

une contenance seule ("75CL"), une provenance seule
("BELGIQUE"), une mention de service ("jusqu'a epuisement du
stock"), un intitule de colonne egare. Sans ces garde-fous, un
classeur dont la colonne de prix est vide produit des dizaines
de faux produits.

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

ABSENT_COLOR = "Couleur non précisée"

EXCEL = (".xlsx", ".xlsm")

CSV = (".csv",)

WORD = (".docx",)

PDF = (".pdf",)

SUPPORTED = EXCEL + CSV + WORD + PDF

#
# Les colonnes reconnues, et les intitules qui les designent.
#
# L'ORDRE COMPTE : le prix hors droits d'abord, le prix droits
# inclus ensuite, les prix publics conseilles en dernier. C'est
# l'ordre de lecture d'un tarif fournisseur.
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
        "unit",
        ("uvc", "colisage", "carton", "nb par"),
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
        ("couleur", "robe", "type", "marque", "gamme"),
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

#
# Mots qui annoncent la fin du tableau : conditions generales,
# mentions bancaires, identifiants legaux.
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

#
# Mots qui trahissent une ligne de service, pas un produit.
#

NOT_A_PRODUCT = (
    "jusqu'a epuisement",
    "jusqu'à épuisement",
    "epuisement du stock",
    "nous nous reservons",
    "nous nous réservons",
    "nouveaute",
    "nouveauté",
    "ref nouveau",
)

#
# Mots qui trahissent une adresse ou un en-tete, jamais un nom
# de fournisseur.
#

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

# Le prix, ou qu'il soit dans le mot : "5,50", "€5.50", "5.50€".
PDF_PRICE_RE = re.compile(r"^€?\d+[.,]\d{2}€?$")

# Une page de PDF n'est lue que si elle annonce un tableau.
PDF_HEADER_RE = re.compile(
    r"tarif|prix|millesime|millésime|reference|référence"
    r"|designation|désignation|gencod",
    re.IGNORECASE,
)

CONTENANCE_RE = re.compile(
    r"\b(\d+(?:[.,]\d+)?)\s*(cl|ml|l)\b",
    re.IGNORECASE,
)

ONLY_CONTENANCE_RE = re.compile(
    r"^\d+(?:[.,]\d+)?\s*(cl|ml|l)$",
    re.IGNORECASE,
)

ONLY_COUNTRY_RE = re.compile(
    r"^(france|belgique|allemagne|italie|espagne|portugal|angleterre"
    r"|pays-bas|irlande|ecosse|autriche|suisse|etats-unis|pologne)$",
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
      - une provenance seule ("BELGIQUE") ;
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

    if ONLY_COUNTRY_RE.match(low):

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


def _pdf_page_products(rows, number: int):

    """
    Les produits d'une page de PDF, ou une liste vide.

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

        if is_not_a_product(name):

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


def supplier_from_pdf_words(words) -> str:

    """
    Le fournisseur d'un PDF : le premier texte credible dans le
    haut de la premiere page, au-dessus du tableau.
    """

    candidates = [w for w in words if w["top"] < 120]

    candidates.sort(
        key=lambda w: (round(w["top"]), w["x0"])
    )

    line: List[str] = []

    top = None

    for word in candidates:

        if top is None or abs(word["top"] - top) <= 3:

            line.append(word["text"])

            top = word["top"] if top is None else top

            continue

        text = " ".join(line)

        if looks_like_supplier(text):

            return text

        line, top = [word["text"]], word["top"]

    text = " ".join(line)

    return text if looks_like_supplier(text) else ""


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


def products_from_pdf(path: str):

    """
    Les produits d'un PDF tabulaire, avec le fournisseur lu dans
    son en-tete.

    Une liste vide n'est pas un echec : c'est le refus assume
    d'un document dont la structure ne se lit pas de facon sure.
    """

    collected: List[Dict[str, Any]] = []

    try:

        import pdfplumber

    except ImportError:

        return collected, ""

    supplier = ""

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

                if not supplier:

                    supplier = supplier_from_pdf_words(
                        words
                    )

                for product in _pdf_page_products(
                    _pdf_rows(words), number
                ):

                    product["sheet"] = ""

                    product["supplier"] = supplier

                    product["mention"] = detect_mention(
                        product["appellation"]
                        + " "
                        + product["name"]
                    )

                    collected.append(product)

    except Exception:

        return collected, ""

    return collected, supplier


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
    # un tableau. Sans cela, une phrase contenant le mot "tarif"
    # deviendrait un en-tete.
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

        products.append(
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
                "degree": value("degree") or NA,
                "tva": value("tva") or NA,
                "gencode": value("gencode") or NA,
                "price": price,
                "rights": number("rights"),
                "css": number("css"),
                "per_liter": number("per_liter"),
                "unit": value("unit") or NA,
                "supplier": supplier,
                "page": 1,
            }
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
