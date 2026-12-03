"""
Moteur d'extraction de tableaux generique.

Le role d'une colonne est deduit du SENS de son en-tete, jamais
d'un nom propre.

Fonctionne sur toute source tabulaire : Excel, CSV, tableau
reconstruit depuis un PDF ou un Word.

Garde-fous :

    - ligne sans client, sans fournisseur ET sans produit : ignoree
    - ligne de totaux ("Total ...") : ignoree
    - tableau croise sans colonne d'identite : ecarte
"""

import re
import unicodedata
from typing import Any
from typing import Dict
from typing import List
from typing import Optional


class TableExtractionEngine:

    COLUMN_ROLES = {
        "client": (
            "client",
            "clients",
            "acheteur",
            "raison sociale",
            "nom client",
            "compte",
            "enseigne",
            "magasin",
        ),
        "supplier": (
            "fournisseur",
            "fournisseurs",
            "supplier",
            "vendeur",
            "grossiste",
            "livreur",
        ),
        "product": (
            "produit",
            "produits",
            "article",
            "reference",
            "r\u00e9f\u00e9rence",
            "designation",
            "d\u00e9signation",
            "libelle",
            "libell\u00e9",
            "description",
            "prestation",
            "cuvee",
            "cuv\u00e9e",
        ),
        "revenue": (
            "ca brut",
            "ca ht",
            "chiffre d'affaires",
            "chiffre d affaires",
            "montant ht",
            "total ht",
            "montant total",
            "ca",
            "ca total",
            "montant",
            "prix total",
            "tarif ht",
        ),
        "commission": (
            "commission (\u20ac)",
            "commission (eur)",
            "commissions (\u20ac)",
            "commission",
            "commissions",
            "remise",
            "ristourne",
            "marge",
        ),
        "commission_manual": (
            "commission manuelle",
            "commission manuel",
            "correction commission",
        ),
        "commission_paid": (
            "commissions payees",
            "commissions pay\u00e9es",
            "commission payee",
            "commission pay\u00e9e",
            "paye",
            "pay\u00e9",
            "regle",
            "r\u00e9gl\u00e9",
            "encaisse",
            "encaiss\u00e9",
        ),
        "commission_rate": (
            "commission (%)",
            "taux",
            "taux de commission",
            "pourcentage",
            "%",
        ),
        "price": (
            "prix unitaire",
            "prix ht",
            "prix de vente",
            "prix",
            "p.u",
            "pu ht",
            "tarif",
            "tarif unitaire",
            "pvc",
        ),
        "quantity": (
            "quantite",
            "quantit\u00e9",
            "qte",
            "qt\u00e9",
            "nombre",
            "nb",
            "volume",
            "colis",
            "cartons",
            "bouteilles",
        ),
        "period": (
            "mois",
            "periode",
            "p\u00e9riode",
            "mois de vente",
        ),
        "order_date": (
            "date de commande",
            "date commande",
            "date de vente",
            "date facture",
            "date",
        ),
        "ean": (
            "ean",
            "ean13",
            "code barre",
            "code-barres",
            "gencod",
        ),
        "objective": (
            "objectif",
            "objectifs",
            "cible",
            "budget",
        ),
        "packaging": (
            "conditionnement",
            "packaging",
            "colisage",
            "format",
            "contenant",
        ),
    }

    #
    # Ordre de reconnaissance : les roles les plus specifiques
    # d'abord, pour que "Commission (\u20ac)" ne soit pas pris pour
    # "Commission (%)", ni "Commissions Pay\u00e9es" pour "Commission".
    #

    PRIORITY = (
        "commission_manual",
        "commission_paid",
        "commission_rate",
        "commission",
        "order_date",
        "period",
        "price",
        "revenue",
    )

    MIN_LABEL_LENGTH = 2

    TOTAL_MARKERS = (
        "total",
        "sous-total",
        "sous total",
        "somme",
        "cumul",
        "moyenne generale",
    )

    def __init__(self):

        self.header_index = None

        self.mapping: Dict[str, int] = {}

        self.rows: List[Dict[str, Any]] = []

        self.score = 0.0

        self.skipped_totals = 0

        self.skipped_empty = 0

        self.is_cross_table = False

    def normalize(
        self,
        value: Any,
    ) -> str:

        if value is None:
            return ""

        text = str(value).strip().upper()

        text = unicodedata.normalize(
            "NFKD",
            text,
        )

        text = "".join(
            c for c in text
            if not unicodedata.combining(c)
        )

        return re.sub(
            r"\s+",
            " ",
            text,
        ).strip()

    def _looks_like_header(
        self,
        row: List[Any],
    ) -> float:

        cells = [
            self.normalize(c)
            for c in row
            if c is not None
            and str(c).strip()
        ]

        if len(cells) < 2:
            return 0.0

        labels = 0

        for cell in cells:

            if cell in ("", "NAN"):
                continue

            if re.fullmatch(
                r"[-+]?[0-9\s.,\u20ac%]+",
                cell,
            ):
                continue

            if len(cell) <= 40:
                labels += 1

        return labels / len(cells)

    def _header_score(
        self,
        row: List[Any],
    ) -> float:

        if self._looks_like_header(row) < 0.6:
            return 0.0

        normalized = [
            self.normalize(c)
            for c in row
        ]

        matched = 0

        for role, aliases in (
            self.COLUMN_ROLES.items()
        ):

            for alias in aliases:

                wanted = self.normalize(alias)

                if any(
                    wanted == cell
                    or wanted in cell
                    for cell in normalized
                    if cell
                ):
                    matched += 1

                    break

        return matched

    def _find_header(
        self,
        matrix: List[List[Any]],
    ) -> int:

        best_index = 0

        best_score = -1.0

        for index, row in enumerate(
            matrix[:15]
        ):

            score = self._header_score(row)

            if score > best_score:

                best_score = score

                best_index = index

        return best_index

    def _map_columns(
        self,
        header: List[Any],
    ) -> Dict[str, int]:

        normalized = [
            self.normalize(c)
            for c in header
        ]

        mapping: Dict[str, int] = {}

        taken = set()

        #
        # 1. correspondance exacte, roles prioritaires d'abord
        #

        ordered = [
            role
            for role in self.PRIORITY
            if role in self.COLUMN_ROLES
        ]

        ordered += [
            role
            for role in self.COLUMN_ROLES
            if role not in ordered
        ]

        for role in ordered:

            aliases = self.COLUMN_ROLES[role]

            for alias in sorted(
                aliases,
                key=len,
                reverse=True,
            ):

                wanted = self.normalize(alias)

                for index, cell in enumerate(
                    normalized
                ):

                    if not cell or index in taken:
                        continue

                    if cell == wanted:

                        mapping[role] = index

                        taken.add(index)

                        break

                if role in mapping:
                    break

        #
        # 2. correspondance partielle pour les roles manquants
        #

        for role in ordered:

            if role in mapping:
                continue

            aliases = self.COLUMN_ROLES[role]

            for alias in sorted(
                aliases,
                key=len,
                reverse=True,
            ):

                wanted = self.normalize(alias)

                for index, cell in enumerate(
                    normalized
                ):

                    if not cell or index in taken:
                        continue

                    if wanted in cell:

                        mapping[role] = index

                        taken.add(index)

                        break

                if role in mapping:
                    break

        return mapping

    def _to_float(
        self,
        value: Any,
    ) -> Optional[float]:

        if value is None:
            return None

        if isinstance(value, bool):
            return None

        if isinstance(value, (int, float)):

            number = float(value)

            if number != number:
                return None

            return number

        text = str(value).strip()

        if not text:
            return None

        text = (
            text.replace("\u20ac", "")
            .replace("\u202f", "")
            .replace("\u00a0", "")
            .replace("%", "")
            .replace(" ", "")
        )

        if "," in text and "." in text:

            text = (
                text.replace(".", "")
                .replace(",", ".")
            )

        elif "," in text:

            text = text.replace(",", ".")

        try:

            return float(text)

        except ValueError:

            return None

    def _to_text(
        self,
        value: Any,
    ) -> str:

        if value is None:
            return ""

        text = str(value).strip()

        if text.lower() in (
            "nan",
            "none",
            "nat",
        ):
            return ""

        if len(text) < self.MIN_LABEL_LENGTH:
            return ""

        return text

    def _is_total_row(
        self,
        raw: List[Any],
    ) -> bool:

        for cell in raw[:3]:

            text = self._to_text(cell)

            if not text:
                continue

            low = text.lower()

            for marker in self.TOTAL_MARKERS:

                if low.startswith(marker):
                    return True

        return False

    def _to_period(
        self,
        value: Any,
    ) -> str:

        text = self._to_text(value)

        if not text:
            return ""

        match = re.match(
            r"^(\d{4})[-/](\d{1,2})",
            text,
        )

        if match:

            month = int(match.group(2))

            if 1 <= month <= 12:

                return (
                    f"{match.group(1)}-"
                    f"{month:02d}"
                )

            return match.group(1)

        match = re.match(
            r"^(\d{1,2})[-/](\d{1,2})[-/](\d{4})",
            text,
        )

        if match:

            day = int(match.group(1))

            month = int(match.group(2))

            year = match.group(3)

            if month > 12 and day <= 12:

                month = day

            if 1 <= month <= 12:

                return f"{year}-{month:02d}"

            return year

        match = re.match(
            r"^(\d{1,2})[-/](\d{4})$",
            text,
        )

        if match:

            month = int(match.group(1))

            if 1 <= month <= 12:

                return (
                    f"{match.group(2)}-"
                    f"{month:02d}"
                )

            return match.group(2)

        return text

    def analyze(
        self,
        matrix: List[List[Any]],
        source: str = "",
    ) -> List[Dict[str, Any]]:

        self.header_index = None
        self.mapping = {}
        self.rows = []
        self.score = 0.0
        self.skipped_totals = 0
        self.skipped_empty = 0
        self.is_cross_table = False

        if not matrix:
            return []

        header_index = self._find_header(matrix)

        header = matrix[header_index]

        score = self._header_score(header)

        if score < 2:
            return []

        mapping = self._map_columns(header)

        if not mapping:
            return []

        has_identity_column = (
            "client" in mapping
            or "supplier" in mapping
            or "product" in mapping
        )

        money_columns = sum(
            1
            for role in (
                "revenue",
                "commission",
                "price",
                "objective",
            )
            if role in mapping
        )

        if (
            not has_identity_column
            and money_columns >= 1
        ):

            self.is_cross_table = True

            return []

        self.header_index = header_index

        self.mapping = mapping

        self.score = score

        rows: List[Dict[str, Any]] = []

        for raw in matrix[
            header_index + 1 :
        ]:

            if not raw:
                continue

            if self._is_total_row(raw):

                self.skipped_totals += 1

                continue

            row = self._build_row(
                raw,
                mapping,
                source,
            )

            if row:

                rows.append(row)

            else:

                self.skipped_empty += 1

        self.rows = rows

        return rows

    def _build_row(
        self,
        raw: List[Any],
        mapping: Dict[str, int],
        source: str,
    ) -> Optional[Dict[str, Any]]:

        def cell(role: str) -> Any:

            index = mapping.get(role)

            if index is None or index >= len(raw):
                return None

            return raw[index]

        client = self._to_text(cell("client"))

        supplier = self._to_text(cell("supplier"))

        product = self._to_text(cell("product"))

        revenue = self._to_float(cell("revenue"))

        commission = self._to_float(
            cell("commission")
        )

        rate = self._to_float(
            cell("commission_rate")
        )

        manual = self._to_float(
            cell("commission_manual")
        )

        paid_raw = cell("commission_paid")

        paid = self._to_float(paid_raw)

        price = self._to_float(cell("price"))

        quantity = self._to_float(
            cell("quantity")
        )

        period = self._to_period(cell("period"))

        if not period:

            period = self._to_period(
                cell("order_date")
            )

        ean = self._to_text(cell("ean"))

        packaging = self._to_text(
            cell("packaging")
        )

        order_date = self._to_text(
            cell("order_date")
        )

        has_identity = bool(
            client or supplier or product
        )

        has_amount = any(
            value is not None
            for value in (
                revenue,
                commission,
                price,
            )
        )

        if not has_identity or not has_amount:
            return None

        return {
            "client": client,
            "supplier": supplier,
            "product": product,
            "revenue": revenue,
            "commission": commission,
            "commission_rate": rate,
            "commission_manual": manual,
            "commission_paid": paid,
            "commission_paid_flag": (
                paid is not None and paid == 1
            ),
            "price": price,
            "quantity": quantity,
            "period": period,
            "order_date": order_date,
            "ean": ean,
            "packaging": packaging,
            "source_document": source,
        }

    def summary(self) -> Dict[str, Any]:

        return {
            "header_index": self.header_index,
            "score": self.score,
            "roles": sorted(self.mapping),
            "rows": len(self.rows),
            "totals_skipped": (
                self.skipped_totals
            ),
            "empty_skipped": (
                self.skipped_empty
            ),
            "cross_table": (
                self.is_cross_table
            ),
        }
