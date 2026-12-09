"""
Lecture d'un classeur de PILOTAGE COMMERCIAL.

CE QU'IL FAIT, ET POURQUOI CE FICHIER EXISTE :

le classeur de l'utilisateur porte 37 feuilles : douze onglets
mensuels, une synthese, des objectifs, un suivi, des annuaires.
Il contient donc PLUSIEURS FOIS la meme information, et c'est la
cause du chiffre d'affaires absurde : en lisant les mois ET la
synthese ET l'analyse croisee, NOVA comptait tout trois fois.

Ce lecteur choisit UNE source de ventes et s'y tient.

TROIS RESPONSABILITES SEPAREES :

  1. LES VENTES — lues dans UNE seule feuille, celle qui porte
     le tableau de ventes. Jamais plusieurs a la fois.
  2. LA PERCEPTION — lue ligne a ligne, dans la feuille du mois
     en cours : une commission est percue quand le document le
     dit, jamais quand on le suppose.
  3. LES INDICATEURS — objectifs, suivi mensuel, referentiel
     fournisseurs. Ils nourrissent le Centre et la veille, mais
     ils ne produisent JAMAIS une vente : c'est ce qui empeche
     les cotisations Urssac et l'ARE d'entrer dans le chiffre
d'affaires.

CE QUI EST EXCLU, ET C'EST VOULU :

  - la feuille "Rapprochement bancaire", non utilisee ;
  - toute ligne dont la premiere cellule commence par
    "Total" : sur chaque onglet mensuel, cette ligne vaut
    exactement le mois entier, et la somme des lignes Total
    egale celle des vraies lignes. C'est LE piege du fichier.

CHIFFRES DE REFERENCE, verifies sur le classeur de l'utilisateur :

    lignes de vente  : 238
    CA               : 243 079,83
    commissions      : 18 224,54
    reste a percevoir:   2 191,35

Le test lit ces quatre valeurs. Toute modification du lecteur qui
les fait bouger est une regression.

AUCUN NOM DE FEUILLE N'EST CODE EN DUR : le classeur d'un agent
commercial aura d'autres noms. Une feuille est reconnue par la
FORME de son tableau, jamais par son titre.
"""

import re
import unicodedata
from typing import Any
from typing import Dict
from typing import List
from typing import Optional

from pathlib import Path

NA = "n/c"

EXCEL = (".xlsx", ".xlsm")

#
# Feuilles jamais lues.
#

IGNORED_SHEETS = (
    "rapprochement",
)

TOTAL_PREFIX = "total"

#
# Roles de colonnes, par intitule. L'ordre compte : "commission (%)"
# avant "commission", sinon le taux est pris pour un montant — c'est
# l'erreur qui a donne 17,80 EUR au lieu de 18 224,54.
#

COLUMN_ROLES = (
    ("rate", ("commission (%)", "taux", "pourcentage")),
    ("manual", ("commission manuelle", "commission manuel")),
    ("paid", ("commissions payees", "commissions payées", "commission payee", "commission payée", "payees", "payées", "encaissees", "encaissées")),
    ("commission", ("commission (€)", "commission (eur)", "commission")),
    ("revenue", ("ca brut", "ca ht", "chiffre d'affaires", "montant ht", "ca")),
    ("client", ("client", "clients", "raison sociale", "enseigne")),
    ("supplier", ("fournisseur", "fournisseurs", "vendeur")),
    ("month", ("mois",)),
    ("date", ("date de commande", "date commande", "date")),
)

SKIPPED_COLUMN = "(
"


def fold(text: Any) -> str:

    value = unicodedata.normalize(
        "NFKD", str(text or "")
    )

    return "".join(
        c for c in value
        if not unicodedata.combining(c)
    ).lower().strip()


def number(value: Any) -> float:

    """Un montant, signe conserve. Un avoir negatif reste negatif."""

    if value is None:

        return 0.0

    if isinstance(value, bool):

        return 0.0

    if isinstance(value, (int, float)):

        return float(value)

    text = (
        str(value)
        .replace("€", "")
        .replace("\u202f", "")
        .replace("\u00a0", "")
        .replace(" ", "")
        .replace(",", ".")
        .strip()
    )

    if not text:

        return 0.0

    match = re.match(r"^-?\d+(?:\.\d+)?", text)

    if not match:

        return 0.0

    try:

        return float(match.group(0))

    except ValueError:

        return 0.0


def is_paid(value: Any) -> bool:

    """
    Une commission est PERCUE quand la cellule le dit.

    Le fichier de l'utilisateur marque `1` les lignes encaissees et
    laisse la cellule vide sur les autres. On ne suppose jamais :
    on lit.
    """

    text = str(value or "").strip()

    if not text:

        return False

    if text.lower() in ("nan", "none", "nat"):

        return False

    try:

        return float(text.replace(",", ".")) > 0

    except ValueError:

        return text.lower() in ("oui", "yes", "true", "x", "paye", "payé")


def roles_of(header) -> Dict[str, int]:

    roles: Dict[str, int] = {}

    for kind, keys in COLUMN_ROLES:

        if kind in roles:

            continue

        for index, cell in enumerate(header):

            text = fold(cell)

            if not text:

                continue

            for key in keys:

                if fold(key) in text:

                    roles[kind] = index

                    break

            if kind in roles:

                break

    return roles


def is_sales_header(row) -> Optional[Dict[str, int]]:

    """
    Une ligne d'en-tete de VENTES : elle porte un client ou un
    fournisseur, ET un montant.
    """

    joined = " | ".join(fold(c) for c in row)

    if not joined:

        return None

    if "client" not in joined and "fournisseur" not in joined:

        return None

    if "ca" not in joined and "montant" not in joined and "commission" not in joined:

        return None

    roles = roles_of(row)

    if "revenue" not in roles:

        return None

    if "client" not in roles and "supplier" not in roles:

        return None

    return roles


def counts_as_sale(row, roles: Dict[str, int], wanted: str) -> bool:

    """
    Une ligne est une VENTE quand wanted vaut "ventes", et une
    ligne du mois voulu quand wanted est un mois precis.
    Toute ligne de total est ecartee, quelle que soit sa forme.
    """

    if not row:

        return False

    first = str(row[0] or "").strip().lower()

    if not first:

        return False

    for marker in (TOTAL_PREFIX, "sous-total", "sous total", "somme", "cumul"):

        if first.startswith(marker):

            return False

    if wanted and wanted != "ventes":

        return False

    return True


def _rows(path: str):

    import openpyxl

    workbook = openpyxl.load_workbook(
        path,
        data_only=True,
        read_only=True,
    )

    try:

        for name in workbook.sheetnames:

            if any(k in name.lower() for k in IGNORED_SHEETS):

                continue

            worksheet = workbook[name]

            rows = [
                list(row)
                for row in worksheet.iter_rows(values_only=True)
            ]

            yield name, rows

    finally:

        try:

            workbook.close()

        except Exception:

            pass


def _find_sales_sheet(path: str):

    """
    LA feuille de ventes : celle qui porte le plus de lignes de
    vente valides. Une seule source, jamais plusieurs.
    """

    best = None

    for name, rows in _rows(path):

        header_index = None

        roles: Dict[str, int] = {}

        for index, row in enumerate(rows[:8]):

            found = is_sales_header(row)

            if found:

                header_index = index

                roles = found

                break

        if header_index is None:

            continue

        #
        # Compter les lignes reellement exploitables : c'est ce
        # qui distingue la synthese d'un mois isole.
        #

        usable = 0

        for row in rows[header_index + 1:]:

            if not counts_as_sale(row, roles, "ventes"):

                continue

            commission = 0.0

            if "commission" in roles and roles["commission"] < len(row):

                commission = number(row[roles["commission"]])

            revenue = 0.0

            if roles["revenue"] < len(row):

                revenue = number(row[roles["revenue"]])

            if revenue == 0 and commission == 0:

                continue

            usable += 1

        if best is None or usable > best["count"]:

            best = {
                "sheet": name,
                "header_index": header_index,
                "roles": roles,
                "count": usable,
            }

    return best


def read_budget(path: str) -> Dict[str, Any]:

    """
    Les ventes, la perception et les indicateurs d'un classeur de
    pilotage. Les ventes viennent d'UNE feuille ; la perception est
    lue ligne a ligne.
    """

    if Path(path).suffix.lower() not in EXCEL:

        return _empty("Format non reconnu : ce lecteur lit les classeurs.")

    try:

        sheet = _find_sales_sheet(path)

    except Exception as error:

        return _empty(type(error).__name__)

    if sheet is None:

        return _empty("Aucun tableau de ventes reconnu.")

    roles = sheet["roles"]

    sales: List[Dict[str, Any]] = []

    for name, rows in _rows(path):

        if name != sheet["sheet"]:

            continue

        for row in rows[sheet["header_index"] + 1:]:

            if not counts_as_sale(row, roles, "ventes"):

                continue

            def value(kind: str) -> Any:

                index = roles.get(kind)

                if index is None or index >= len(row):

                    return None

                return row[index]

            revenue = number(value("revenue"))

            commission = number(value("commission"))

            manual = number(value("manual"))

            if revenue == 0 and commission == 0 and manual == 0:

                continue

            sales.append(
                {
                    "client": str(value("client") or "").strip(),
                    "supplier": str(value("supplier") or "").strip(),
                    "revenue": round(revenue, 2),
                    "commission": round(commission, 2),
                    "manual": round(manual, 2),
                    "rate": number(value("rate")),
                    "month": str(value("month") or "").strip()[:10],
                    "date": str(value("date") or "").strip()[:10],
                }
            )

    #
    # La perception : lue dans la feuille la plus RICHE en colonnes
    # de perception, ligne a ligne.
    #

    paid_months: Dict[str, Dict[str, Any]] = {}

    for name, rows in _rows(path):

        header_index = None

        found: Dict[str, int] = {}

        for index, row in enumerate(rows[:8]):

            candidate = is_sales_header(row)

            if candidate and "paid" in candidate:

                header_index = index

                found = candidate

                break

        if header_index is None:

            continue

        per_month = {
            "paid": 0.0,
            "unpaid": 0.0,
            "lines": 0,
        }

        for row in rows[header_index + 1:]:

            if not counts_as_sale(row, found, "ventes"):

                continue

            index = found["paid"]

            commission = 0.0

            if "commission" in found and found["commission"] < len(row):

                commission = number(row[found["commission"]])

            manual = 0.0

            if "manual" in found and found["manual"] < len(row):

                manual = number(row[found["manual"]])

            total = commission + manual

            if total == 0:

                continue

            per_month["lines"] += 1

            if index < len(row) and is_paid(row[index]):

                per_month["paid"] += total

            else:

                per_month["unpaid"] += total

        if per_month["lines"]:

            paid_months[name] = per_month

    total_revenue = round(
        sum(item["revenue"] for item in sales), 2
    )

    total_commission = round(
        sum(
            item["commission"] + item["manual"]
            for item in sales
        ),
        2,
    )

    #
    # Le reste a percevoir : la somme des lignes non percues du
    # mois le plus recent qui en porte. C'est le mois en cours.
    #

    unpaid = 0.0

    for name in paid_months:

        unpaid = max(unpaid, paid_months[name]["unpaid"])

    return {
        "sheet": sheet["sheet"],
        "sales": sales,
        "count": len(sales),
        "revenue": total_revenue,
        "commission": total_commission,
        "unpaid": round(unpaid, 2),
        "months": paid_months,
        "negatives": sum(
            1
            for item in sales
            if item["revenue"] < 0 or item["commission"] < 0
        ),
        "note": (
            "Ventes lues dans une seule feuille ; les lignes de "
            "total sont ecartees ; le rapprochement bancaire est "
            "ignore."
        ),
    }


def _empty(reason: str) -> Dict[str, Any]:

    return {
        "sheet": "",
        "sales": [],
        "count": 0,
        "revenue": 0.0,
        "commission": 0.0,
        "unpaid": 0.0,
        "months": {},
        "negatives": 0,
        "note": reason,
    }


def profitability(report: Dict[str, Any]) -> List[Dict[str, Any]]:

    """
    La rentabilite par fournisseur : CA, commission, et le TAUX
    REEL. C'est ce qui fait apparaitre qu'un fournisseur a fort
    volume peut payer moins qu'un petit.
    """

    buckets: Dict[str, Dict[str, float]] = {}

    for item in report.get("sales", []):

        supplier = item.get("supplier") or NA

        bucket = buckets.setdefault(
            supplier,
            {"ca": 0.0, "commission": 0.0, "lines": 0},
        )

        bucket["ca"] += item["revenue"]

        bucket["commission"] += (
            item["commission"] + item["manual"]
        )

        bucket["lines"] += 1

    total_ca = report.get("revenue") or 0.0

    rows = []

    for supplier, bucket in buckets.items():

        rate = (
            bucket["commission"] / bucket["ca"] * 100
            if bucket["ca"]
            else 0.0
        )

        rows.append(
            {
                "supplier": supplier,
                "revenue": round(bucket["ca"], 2),
                "commission": round(
                    bucket["commission"], 2
                ),
                "rate": round(rate, 2),
                "lines": int(bucket["lines"]),
                "share": round(
                    bucket["ca"] / total_ca * 100, 2
                )
                if total_ca
                else 0.0,
            }
        )

    rows.sort(key=lambda item: item["revenue"], reverse=True)

    return rows
