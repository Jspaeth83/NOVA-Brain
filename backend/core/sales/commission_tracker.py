"""
Suivi des commissions reglees.

Certains fournisseurs paient leurs commissions au fil de l'eau.
La colonne de reglement existe dans les onglets mensuels, pas
toujours dans la feuille de synthese.

Ce module lit cette colonne SEPAREMENT des ventes : il ne touche
jamais au chiffre d'affaires ni au compte des ventes. Il expose,
par fournisseur et par mois :

    - le total des commissions de la synthese
    - le total regle, quand il est chiffre
    - le nombre de lignes marquees comme reglees

Aucun statut n'est invente : la forme de la colonne varie d'un
document a l'autre, le moteur restitue ce qu'il lit et rien de
plus.
"""

import re
from collections import defaultdict
from pathlib import Path
from typing import Any
from typing import Dict
from typing import List


class CommissionTracker:

    PAID_ALIASES = (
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
    )

    MANUAL_ALIASES = (
        "commission manuelle",
        "commission manuel",
    )

    SUPPLIER_ALIASES = (
        "fournisseur",
        "fournisseurs",
        "supplier",
    )

    PERIOD_ALIASES = (
        "mois",
        "periode",
        "p\u00e9riode",
    )

    def _normalize(self, value: Any) -> str:

        if value is None:
            return ""

        text = str(value).strip().lower()

        return re.sub(r"\s+", " ", text)

    def _find_column(
        self,
        header: List[Any],
        aliases,
    ):

        for index, cell in enumerate(header):

            name = self._normalize(cell)

            if not name:
                continue

            for alias in aliases:

                if name.startswith(alias):
                    return index

        return None

    def _to_float(self, value: Any):

        if value is None:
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

    def _text(self, value: Any) -> str:

        if value is None:
            return ""

        text = str(value).strip()

        if text.lower() in (
            "nan",
            "none",
            "nat",
        ):
            return ""

        return text

    def _period(self, value: Any) -> str:

        text = self._text(value)

        if not text:
            return ""

        match = re.match(
            r"^(\d{4})[-/](\d{1,2})",
            text,
        )

        if match:

            return (
                f"{match.group(1)}-"
                f"{int(match.group(2)):02d}"
            )

        return text

    def read_workbook(
        self,
        path: str,
    ) -> Dict[str, Any]:

        import openpyxl

        paid_by_supplier = defaultdict(float)

        flagged_by_supplier = defaultdict(int)

        manual_by_supplier = defaultdict(float)

        per_month: Dict[
            str,
            Dict[str, Any],
        ] = {}

        sheets = []

        try:

            workbook = openpyxl.load_workbook(
                path,
                read_only=True,
                data_only=True,
            )

        except Exception as error:

            return {
                "error": str(error),
                "sheets": [],
            }

        for sheet in workbook.sheetnames:

            worksheet = workbook[sheet]

            iterator = worksheet.iter_rows(
                values_only=True
            )

            header = None

            for row in iterator:

                cells = list(row)

                if not any(
                    c is not None and str(c).strip()
                    for c in cells
                ):
                    continue

                header = cells

                break

            if not header:
                continue

            supplier_index = self._find_column(
                header,
                self.SUPPLIER_ALIASES,
            )

            if supplier_index is None:
                continue

            paid_index = self._find_column(
                header,
                self.PAID_ALIASES,
            )

            manual_index = self._find_column(
                header,
                self.MANUAL_ALIASES,
            )

            period_index = self._find_column(
                header,
                self.PERIOD_ALIASES,
            )

            month = ""

            found_paid = False

            for row in iterator:

                cells = list(row)

                if not any(
                    c is not None and str(c).strip()
                    for c in cells
                ):
                    continue

                if period_index is not None and (
                    not month
                ):

                    if period_index < len(cells):

                        month = self._period(
                            cells[period_index]
                        )

                if supplier_index >= len(cells):
                    continue

                supplier = self._text(
                    cells[supplier_index]
                )

                if not supplier:
                    continue

                if paid_index is not None:

                    value = self._to_float(
                        cells[paid_index]
                        if paid_index
                        < len(cells)
                        else None
                    )

                    if value is not None:

                        found_paid = True

                        if value == 1:

                            flagged_by_supplier[
                                supplier
                            ] += 1

                        elif value > 1:

                            paid_by_supplier[
                                supplier
                            ] += value

                if manual_index is not None:

                    value = self._to_float(
                        cells[manual_index]
                        if manual_index
                        < len(cells)
                        else None
                    )

                    if value:

                        manual_by_supplier[
                            supplier
                        ] += value

            if paid_index is not None:

                per_month[sheet] = {
                    "has_payment_column": (
                        found_paid
                    ),
                    "month": month,
                }

                sheets.append(sheet)

        try:

            workbook.close()

        except Exception:

            pass

        return {
            "paid_by_supplier": {
                key: round(value, 2)
                for key, value in (
                    paid_by_supplier.items()
                )
            },
            "flagged_by_supplier": dict(
                flagged_by_supplier
            ),
            "manual_by_supplier": {
                key: round(value, 2)
                for key, value in (
                    manual_by_supplier.items()
                )
            },
            "sheets_with_payment": sheets,
            "per_month": per_month,
            "error": "",
        }

    def analyze(
        self,
        sales,
        workbook_path: str = "",
    ) -> Dict[str, Any]:

        commission = defaultdict(float)

        lines = defaultdict(int)

        for sale in sales or []:

            supplier = (
                sale.supplier or "non declare"
            )

            commission[
                supplier
            ] += sale.commission

            lines[supplier] += 1

        payments = {
            "paid_by_supplier": {},
            "flagged_by_supplier": {},
            "manual_by_supplier": {},
            "sheets_with_payment": [],
            "per_month": {},
            "error": "",
        }

        if workbook_path:

            payments = self.read_workbook(
                workbook_path
            )

        rows = []

        for supplier, amount in sorted(
            commission.items(),
            key=lambda item: item[1],
            reverse=True,
        ):

            amount = round(amount, 2)

            settled = payments[
                "paid_by_supplier"
            ].get(supplier, 0.0)

            flagged = payments[
                "flagged_by_supplier"
            ].get(supplier, 0)

            manual = payments[
                "manual_by_supplier"
            ].get(supplier, 0.0)

            rows.append(
                {
                    "supplier": supplier,
                    "lines": lines[supplier],
                    "commission": amount,
                    "commission_manual": (
                        manual
                    ),
                    "commission_paid": (
                        settled
                    ),
                    "commission_paid_lines": (
                        flagged
                    ),
                    "remaining": round(
                        amount - settled,
                        2,
                    ),
                    "share": (
                        round(
                            settled
                            / amount
                            * 100,
                            2,
                        )
                        if amount > 0
                        else 0.0
                    ),
                }
            )

        total = round(
            sum(commission.values()),
            2,
        )

        settled_total = round(
            sum(
                payments[
                    "paid_by_supplier"
                ].values()
            ),
            2,
        )

        return {
            "by_supplier": rows,
            "total_commission": total,
            "total_paid": settled_total,
            "total_remaining": round(
                total - settled_total,
                2,
            ),
            "sheets_with_payment": (
                payments[
                    "sheets_with_payment"
                ]
            ),
            "note": (
                "La colonne de reglement varie "
                "selon les onglets : un drapeau "
                "(1) est compte a part, un "
                "montant est additionne. Les "
                "ventes ne sont jamais "
                "recomptees depuis ces "
                "onglets."
            ),
        }
