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

CE QUI LE REND GENERIQUE :

  1. il cherche la ligne d'en-tete, celle qui porte le plus de
     colonnes reconnues ;
  2. il nomme chaque colonne d'apres son INTITULE, jamais d'apres
     sa position ;
  3. une ligne doit porter un PRIX pour etre un produit ;
  4. le fournisseur est lu sur TOUTE la surface du document ;
  5. l'univers (Bieres, Vins, Spiritueux, Sans alcool, Soft) est
     deduit du VOTE des noms de produits, pas d'un mot trouve dans
     le nom du fichier.

CE QUI N'EST PAS UN PRODUIT :

  - une contenance seule ("75CL") ;
  - une provenance seule ("BELGIQUE", "ALLEMAGNE") ;
  - une mention de service ("jusqu'a epuisement du stock") ;
  - un intitule de colonne egare ("Reference").

LE FOURNISSEUR, LU PARTOUT, ET C'EST LE CORRECTIF :

la lecture s'arretait sur la premiere cellule qui "ressemble a un
nom", AVANT l'en-tete. Sur un tarif dont cette zone ne porte qu'une
adresse, le fournisseur ressortait vide -- et comme l'en-tete passait
avant le dossier, un mauvais nom ecrasait un bon nom de dossier.

Desormais on regarde partout, dans cet ordre de confiance :

  1. LE TITRE DU DOCUMENT : "NOVA by Horcher - Tarif
     Professionnel 2027" porte le fournisseur mot pour mot ;
  2. le haut de la feuille, avant l'en-tete de tableau ;
  3. le NOM DU FICHIER, debarrasse de ses mots de tarif ;
  4. le NOM DU DOSSIER, s'il ne s'agit pas d'un mot de classement
     ("Tarifs", "Bieres", "Clients" n'en sont pas).

Aucun nom n'est invente : si rien ne convient, le champ reste vide
et l'interface le dit.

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
# L'ORDRE COMPTE : "Vins" et "Bières" avant "Sans alcool". Une
# biere sans alcool est d'abord une biere.
#

UNIVERS_MARKERS = (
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
        "Sans alcool",
        (
            "sans alcool",
            "0.0",
            "sansalcool",
            "desalcoolise",
            "désalcoolisé",
        ),
    ),
)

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

#
# Une provenance seule n'est pas un nom de produit : un classeur
# range par pays en fait de faux produits.
#

ONLY_COUNTRY_RE = re.compile(
    r"^(france|belgique|allemagne|italie|espagne|portugal"
    r"|angleterre|pays-bas|pays bas|irlande|ecosse|autriche|suisse"
    r"|etats-unis|pologne|luxembourg|danemark|suede|norvege|grece"
    r"|hongrie|republique tcheque|slovaquie|roumanie|bulgarie)$",
    re.IGNORECASE,
)

#
# Le nom de fichier et le nom de dossier portent souvent le nom du
# fournisseur. Il faut donc en retirer les mots de tarif.
#

FILE_NOISE = (
    "tarif",
    "tarifs",
    "brochure",
    "catalogue",
    "game",
    "gamme",
    "professionnel",
    "gms",
    "france",
    "references",
    "reference",
    "prix",
)

#
# Un dossier de CLASSEMENT n'est jamais un fournisseur. Sans cette
# liste, un fichier range sous "Tarifs/Bieres/" rendait "Bieres"
# comme nom de fournisseur.
#

CLASSEMENT_FOLDERS = (
    "tarif",
    "tarifs",
    "brochure",
    "brochures",
    "catalogue",
    "catalogues",
    "documents",
    "document",
    "imports",
    "import",
    "divers",
    "archives",
    "archive",
    "clients",
    "client",
    "ventes",
    "vente",
    "commandes",
    "commande",
    "factures",
    "facture",
    "devis",
    "sauvegardes",
    "biere",
    "bieres",
    "vin",
    "vins",
    "spiritueux",
    "soft",
    "softs",
    "sans alcool",
    "epicerie",
    "epiceries",
    "fournisseurs",
    "fournisseur",
    "suppliers",
    "supplier",
)


def fold(text: str) -> str:

    folded = unicodedata.normalize(
        "NFKD", str(text or "")
    )

    return "".join(
        c for c in folded
        if not unicodedata.combining(c)
    ).lower().strip()


def plain_name(text):

    """Minuscules, sans accents ni ponctuation : la forme sur laquelle on compare."""

    value = unicodedata.normalize("NFKD", str(text or ""))

    stripped = "".join(
        c for c in value if not unicodedata.combining(c)
    ).lower()

    return re.sub(r"[^a-z0-9]+", " ", stripped).strip()


def cell_text(value: Any) -> str:

    if value is None:

        return ""

    if isinstance(value, float) and value.is_integer():

        return str(int(value))

    return str(value).strip()


def to_price(value: Any) -> Optional[float]:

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

      - une contenance seule ("75CL") ;
      - une provenance seule ("BELGIQUE") ;
      - une mention de service ;
      - un intitule de colonne egare ("Reference").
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

    for row in rows[:header_index]:

        for cell in (row or []):

            text = cell_text(cell)

            if looks_like_supplier(text):

                return text

    return ""


def supplier_from_title(rows, header_index: int) -> str:

    """
    LE TITRE DU DOCUMENT porte le fournisseur.

    "NOVA by Horcher - Tarif Professionnel 2027" : on retire les
    mots de tarif, l'annee et la ponctuation, et ce qui reste est
    le nom.
    """

    for row in rows[:header_index or len(rows)]:

        for cell in (row or []):

            text = cell_text(cell)

            if not text or len(text) < 8:

                continue

            cleaned = text

            for noise in FILE_NOISE:

                cleaned = re.sub(
                    noise, " ", cleaned, flags=re.IGNORECASE
                )

            cleaned = re.sub(
                r"\b(?:19|20)\d{2}\b", " ", cleaned
            )

            cleaned = re.sub(
                r"[|_\-\u2013\u2014:]+", " ", cleaned
            )

            cleaned = re.sub(r"\s+", " ", cleaned).strip()

            if (
                len(cleaned) >= 3
                and len(cleaned) <= 70
                and re.search(r"[a-zA-Z\u00c0-\u00ff]{2}", cleaned)
                and not re.match(r"^\d", cleaned)
                and column_kind(cleaned) is None
                and plain_name(cleaned)
                not in CLASSEMENT_FOLDERS
            ):

                return cleaned

    return ""


def supplier_from_everywhere(path, rows, header_index) -> str:

    """
    Le fournisseur, lu sur TOUTE la surface du document.

    1. le titre du document ;
    2. le haut de la feuille, avant l'en-tete ;
    3. le nom du fichier, debarrasse de ses mots de tarif ;
    4. le nom du dossier, s'il n'est pas un mot de classement.

    Une seule ligne ne suffit pas : sur un tarif dont le haut ne
    porte qu'une adresse, le fournisseur ressortait vide et
    l'en-tete ecrasait ensuite un bon nom de dossier.
    """

    found = supplier_from_title(rows, header_index)

    if found:

        return found

    found = supplier_from_rows(rows, header_index)

    if found:

        return found

    cleaned = Path(path).stem

    for noise in FILE_NOISE:

        cleaned = re.sub(
            noise, " ", cleaned, flags=re.IGNORECASE
        )

    cleaned = re.sub(r"\b(?:19|20)\d{2}\b", " ", cleaned)

    cleaned = re.sub(r"[_\-\u2013]+", " ", cleaned)

    cleaned = re.sub(r"\s+", " ", cleaned).strip()

    if (
        looks_like_supplier(cleaned)
        and plain_name(cleaned) not in CLASSEMENT_FOLDERS
    ):

        return cleaned

    folder = Path(path).parent.name

    if (
        plain_name(folder) not in CLASSEMENT_FOLDERS
        and looks_like_supplier(folder)
    ):

        return folder

    return ""


def univers_from_texts(*texts) -> str:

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
    noms de produits. C'est le vote des produits qui tranche, pas
    un mot trouve dans le nom du fichier.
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
                handle, delimiter=delimiter
            )
        ]

        yield "csv", rows


def word_tables(path: str):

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


def products_from_rows(
    rows,
    path: str = "",
):

    """
    Une feuille ou un tableau -> des produits, et le fournisseur
    lu sur toute la surface du document.

    Une ligne sans prix n'est pas un produit.
    """

    best_index = None

    best_columns: Dict[str, int] = {}

    for index, row in enumerate(rows):

        columns = detect_columns(row)

        if len(columns) > len(best_columns):

            best_index = index

            best_columns = columns

    if best_index is None or len(best_columns) < 2:

        return [], ""

    if "name" not in best_columns and "reference" not in best_columns:

        return [], ""

    if "price" not in best_columns:

        return [], ""

    supplier = supplier_from_everywhere(
        path, rows, best_index
    )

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
        # porte le rayon ou la provenance, jamais l'univers.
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

        price = to_price(
            row[best_columns["price"]]
            if best_columns["price"] < len(row)
            else None
        )

        if price is None:

            continue

        reference = value("reference")

        if reference and is_not_a_product(reference):

            reference = NA

        product = {
            "name": name,
            "reference": reference or NA,
            "brand": value("brand") or NA,
            "millesime": value("millesime") or NA,
            "color": value("color") or NA,
            "appellation": value("appellation") or NA,
            "family": value("family") or NA,
            "section": section or NA,
            "particularity": value("particularity") or NA,
            "contenance": value("contenance") or NA,
            "degree": value("degree") or NA,
            "tva": value("tva") or NA,
            "gencode": value("gencode") or NA,
            "packaging": value("packaging") or NA,
            "price": price,
            "rights": number("rights"),
            "css": value("css") or NA,
            "per_liter": number("per_liter"),
            "supplier": supplier,
            "page": 1,
        }

        products.append(product)

    if products:

        found_univers = univers_from_products(
            [item["name"] for item in products]
        )

        for item in products:

            item["univers"] = found_univers

    return products, supplier


def products_from_spreadsheet(path: str):

    collected: List[Dict[str, Any]] = []

    supplier = ""

    try:

        sheets = list(
            spreadsheet_rows(path)
        )

    except Exception:

        return collected, supplier

    for sheet, rows in sheets:

        found, name = products_from_rows(
            rows, path
        )

        supplier = supplier or name

        for product in found:

            product["sheet"] = sheet

            product["supplier"] = supplier

        collected.extend(found)

    return collected, supplier


def products_from_word(path: str):

    collected: List[Dict[str, Any]] = []

    try:

        tables = list(word_tables(path))

    except Exception:

        return collected, ""

    supplier = ""

    for index, rows in tables:

        found, name = products_from_rows(
            rows, path
        )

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

    Rend (produits, fournisseur). Le PDF n'est pas encore lu ici :
    la route /tarifs les liste sans les lire.
    """

    suffix = Path(path).suffix.lower()

    if suffix in EXCEL or suffix in CSV:

        return products_from_spreadsheet(path)

    if suffix in WORD:

        return products_from_word(path)

    return [], ""
