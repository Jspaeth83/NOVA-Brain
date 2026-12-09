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
     le plus de lignes de vente. Jamais plusieurs a la fois.
  2. LA PERCEPTION — lue ligne a ligne : une commission est
     percue quand le document le dit, jamais quand on le suppose.
  3. LA RENTABILITE — le taux reel par fournisseur, qui fait
     apparaitre qu'un fort volume peut payer moins qu'un petit.

CE QUI EST EXCLU, ET C'EST VOULU :

  - la feuille "Rapprochement bancaire", non utilisee ;
  - toute ligne dont la premiere cellule commence par
    "Total" : sur chaque onglet mensuel, cette ligne vaut
    exactement le mois entier, et la somme des lignes Total
    egale celle des vraies lignes. C'est LE piege du fichier.

LA CORRESPONDANCE EXACTE PASSE AVANT L'INCLUSION, ET C'EST LA
CORRECTION :

chercher "commission" dans l'intitule tombait sur
"Commission (%)", donc le TAUX etait somme comme un montant —
17,80 EUR au lieu de 18 224,54. Le lecteur cherche d'abord
l'intitule EXACT ("commission (euro)"), puis seulement
l'inclusion. Et une vente est retenue des qu'elle porte UN
montant : CA, commission ou commission manuelle.

AUCUN NOM DE FEUILLE N'EST CODE EN DUR : le classeur d'un agent
commercial aura d'autres noms. Une feuille est reconnue par la
FORME de son tableau, jamais par son titre.

CHIFFRES DE REFERENCE, verifies sur le classeur de l'utilisateur :

    lignes de vente  : 238
    CA               : 243 079,83
    commissions      :  18 224,54
    reste a percevoir:   2 191,35

Toute modification du lecteur qui fait bouger ces valeurs est une
regression.
"""

import re
import unicodedata
from pathlib import Path
from typing import Any
from typing import Dict
from typing import List
from typing import Optional

NA = "n/c"

EXCEL = (".xlsx", ".xlsm")

IGNORED_SHEETS = ("rapprochement",)

TOTAL_MARKERS = (
    "total",
    "sous-total",
    "sous total",
    "somme",
    "cumul",
)

#
# Les roles de colonnes. L'ORDRE DECIDE : le taux, la commission
# manuelle et l'etat de perception passent AVANT la commission
# elle-meme, sinon leurs intitules captent le role.
#

COLUMN_ROLES = (
    (
        "rate",
        (
            "commission (%)",
            "commission (pourcent)",
            "taux de commission",
            "taux",
        ),
    ),
    (
        "manual",
        (
            "commission manuelle (€)",
            "commission manuelle (eur)",
            "commission manuelle",
        ),
    ),
    (
        "paid",
        (
            "commissions payees",
            "commissions payées",
            "commission payee",
            "commission payée",
            "commissions encaissees",
            "commissions encaissées",
        ),
    ),
    (
        "commission",
        (
            "commission (€)",
            "commission (eur)",
            "commission",
        ),
    ),
    (
        "revenue",
        (
            "ca brut (€)",
            "ca brut (eur)",
            "ca brut",
            "ca ht",
            "chiffre d'affaires",
        ),
    ),
    (
        "client",
        ("client", "clients", "raison sociale", "enseigne"),
    ),
    (
        "supplier",
        ("fournisseur", "fournisseurs", "vendeur"),
    ),
    (
        "month",
        ("mois",),
    ),
    (
        "date",
        ("date de commande", "date commande", "date"),
    ),
)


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

    Le classeur marque `1` les lignes encaissees et laisse la
    cellule vide sur les autres. On ne suppose jamais : on lit.
    """

    text = str(value or "").strip()

    if not text:

        return False

    if text.lower() in ("nan", "none", "nat"):

        return False

    try:

        return float(text.replace(",", ".")) > 0

    except ValueError:

        return text.lower() in (
            "oui",
            "yes",
            "true",
            "x",
            "paye",
            "payé",
        )


def roles_of(header) -> Dict[str, int]:

    """
    Le role de chaque colonne.

    La correspondance EXACTE passe avant l'inclusion, et un index
    deja pris ne peut pas etre repris par un autre role. Sans ces
    deux regles, "Commission (%)" prend le role de la commission.
    """

    cells = [fold(c) for c in header]

    roles: Dict[str, int] = {}

    taken = set()

    for kind, keys in COLUMN_ROLES:

        for key in keys:

            wanted = fold(key)

            for index, cell in enumerate(cells):

                if not cell or index in taken:

                    continue

                if cell == wanted:

                    roles[kind] = index

                    taken.add(index)

                    break

            if kind in roles:

                break

    for kind, keys in COLUMN_ROLES:

        if kind in roles:

            continue

        for key in keys:

            wanted = fold(key)

            for index, cell in enumerate(cells):

                if not cell or index in taken:

                    continue

                if wanted in cell:

                    roles[kind] = index

                    taken.add(index)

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

    if "ca" not in joined and "commission" not in joined:

        return None

    roles = roles_of(row)

    if "revenue" not in roles:

        return None

    if "client" not in roles and "supplier" not in roles:

        return None

    return roles


def is_sale_row(row) -> bool:

    """
    Une ligne de vente : elle commence par une valeur, et jamais
    par un mot de total. C'est ce qui empeche un pied de facture
    d'entrer dans le chiffre d'affaires.
    """

    if not row:

        return False

    first = str(row[0] or "").strip().lower()

    if not first:

        return False

    for marker in TOTAL_MARKERS:

        if first.startswith(marker):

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

            yield name, [
                list(row)
                for row in workbook[name].iter_rows(
                    values_only=True
                )
            ]

    finally:

        try:

            workbook.close()

        except Exception:

            pass


def _amounts(row, roles):

    """Les trois montants d'une ligne : CA, commission, manuelle."""

    def value(kind: str):

        index = roles.get(kind)

        if index is None or index >= len(row):

            return None

        return row[index]

    return (
        number(value("revenue")),
        number(value("commission")),
        number(value("manual")),
    )


def _find_sales_sheet(path: str):

    """
    LA feuille de ventes : celle qui porte le PLUS de lignes de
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

        usable = 0

        for row in rows[header_index + 1:]:

            if not is_sale_row(row):

                continue

            revenue, commission, manual = _amounts(row, roles)

            if revenue == 0 and commission == 0 and manual == 0:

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
    Les ventes et la perception d'un classeur de pilotage.

    Les ventes viennent d'UNE feuille ; la perception est lue
    ligne a ligne, dans les feuilles qui la portent.
    """

    if Path(path).suffix.lower() not in EXCEL:

        return _empty(
            "Format non reconnu : ce lecteur lit les classeurs."
        )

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

            if not is_sale_row(row):

                continue

            revenue, commission, manual = _amounts(row, roles)

            if revenue == 0 and commission == 0 and manual == 0:

                continue

            def value(kind: str) -> Any:

                index = roles.get(kind)

                if index is None or index >= len(row):

                    return None

                return row[index]

            sales.append(
                {
                    "client": str(
                        value("client") or ""
                    ).strip(),
                    "supplier": str(
                        value("supplier") or ""
                    ).strip(),
                    "revenue": round(revenue, 2),
                    "commission": round(commission, 2),
                    "manual": round(manual, 2),
                    "rate": number(value("rate")),
                    "month": str(
                        value("month") or ""
                    ).strip()[:10],
                    "date": str(
                        value("date") or ""
                    ).strip()[:10],
                }
            )

    months: Dict[str, Dict[str, Any]] = {}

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

        entry = {"paid": 0.0, "unpaid": 0.0, "lines": 0}

        for row in rows[header_index + 1:]:

            if not is_sale_row(row):

                continue

            _, commission, manual = _amounts(row, found)

            total = commission + manual

            if total == 0:

                continue

            entry["lines"] += 1

            index = found["paid"]

            if index < len(row) and is_paid(row[index]):

                entry["paid"] += total

            else:

                entry["unpaid"] += total

        if entry["lines"]:

            months[name] = entry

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
    # Le reste a percevoir : celui du mois qui en porte le plus.
    # C'est le mois en cours, celui dont les commissions ne sont pas
    # encore rentrees.
    #

    unpaid = max(
        [entry["unpaid"] for entry in months.values()],
        default=0.0,
    )

    return {
        "sheet": sheet["sheet"],
        "sales": sales,
        "count": len(sales),
        "revenue": total_revenue,
        "commission": total_commission,
        "unpaid": round(unpaid, 2),
        "months": months,
        "negatives": sum(
            1
            for item in sales
            if item["revenue"] < 0
            or item["commission"] < 0
        ),
        "note": (
            "Ventes lues dans une seule feuille ; les lignes "
            "de total sont ecartees ; le rapprochement "
            "bancaire est ignore."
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
    volume peut payer moins qu'un petit — le constat qui alimente
    la recherche de nouveaux fournisseurs.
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

    rows.sort(
        key=lambda item: item["revenue"],
        reverse=True,
    )

    return rows
