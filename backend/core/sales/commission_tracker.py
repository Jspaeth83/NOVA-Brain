"""
Suivi des commissions et de leur encaissement.

Modele metier :

    - une facture pro forma est enregistree a sa date de reception ;
    - la facture de commission est emise quand le client paie ;
    - dans les onglets mensuels, la colonne de reglement porte :
          1        -> facture encaissee
          montant  -> montant regle
          vide     -> encore a percevoir
    - la commande impayee est decoupee et collee au mois suivant.

Ce module NE TOUCHE JAMAIS au chiffre d'affaires ni au compte des
ventes. Il lit les onglets mensuels uniquement pour le reglement.
"""

import re
from collections import defaultdict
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

    COMMISSION_ALIASES = (
        "commission (\u20ac)",
        "commission (eur)",
        "commission",
    )

    def _normalize(self, value: Any) -> str:

        if value is None:
            return ""

        return re.sub(
            r"\s+",
            " ",
            str(value).strip().lower(),
        )

    def _find_column(self, header, aliases):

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

        settled_lines = defaultdict(int)

        pending_lines = defaultdict(int)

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
                    c is not None
                    and str(c).strip()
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

            if paid_index is None:
                continue

            manual_index = self._find_column(
                header,
                self.MANUAL_ALIASES,
            )

            period_index = self._find_column(
                header,
                self.PERIOD_ALIASES,
            )

            commission_index = self._find_column(
                header,
                self.COMMISSION_ALIASES,
            )

            month = ""

            month_paid = 0.0

            month_pending = 0.0

            month_settled_lines = 0

            for row in iterator:

                cells = list(row)

                if not any(
                    c is not None
                    and str(c).strip()
                    for c in cells
                ):
                    continue

                if period_index is not None and not month:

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

                commission = self._to_float(
                    cells[commission_index]
                    if commission_index is not None
                    and commission_index < len(cells)
                    else None
                ) or 0.0

                value = self._to_float(
                    cells[paid_index]
                    if paid_index < len(cells)
                    else None
                )

                #
                # 1 = facture encaissee.
                # Montant > 1 = montant regle.
                # Rien = encore a percevoir.
                #

                if value is not None and value == 1:

                    paid_by_supplier[
                        supplier
                    ] += commission

                    settled_lines[
                        supplier
                    ] += 1

                    month_settled_lines += 1

                    month_paid += commission

                elif value is not None and value > 1:

                    paid_by_supplier[
                        supplier
                    ] += value

                    settled_lines[
                        supplier
                    ] += 1

                    month_settled_lines += 1

                    month_paid += value

                else:

                    pending_lines[
                        supplier
                    ] += 1

                    month_pending += commission

                if manual_index is not None:

                    manual = self._to_float(
                        cells[manual_index]
                        if manual_index
                        < len(cells)
                        else None
                    )

                    if manual:

                        manual_by_supplier[
                            supplier
                        ] += manual

            if month or month_settled_lines:

                per_month[sheet] = {
                    "month": month or sheet,
                    "paid": round(
                        month_paid,
                        2,
                    ),
                    "pending": round(
                        month_pending,
                        2,
                    ),
                    "settled_lines": (
                        month_settled_lines
                    ),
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
            "settled_lines": dict(
                settled_lines
            ),
            "pending_lines": dict(
                pending_lines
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
            "settled_lines": {},
            "pending_lines": {},
            "manual_by_supplier": {},
            "sheets_with_payment": [],
            "per_month": {},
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

            rows.append(
                {
                    "supplier": supplier,
                    "lines": lines[supplier],
                    "commission": amount,
                    "commission_manual": (
                        payments[
                            "manual_by_supplier"
                        ].get(supplier, 0.0)
                    ),
                    "settled": settled,
                    "settled_lines": (
                        payments[
                            "settled_lines"
                        ].get(supplier, 0)
                    ),
                    "pending_lines": (
                        payments[
                            "pending_lines"
                        ].get(supplier, 0)
                    ),
                    "pending": round(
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
            "per_month": payments[
                "per_month"
            ],
            "total_commission": total,
            "total_settled": settled_total,
            "total_pending": round(
                total - settled_total,
                2,
            ),
            "note": (
                "Dans la colonne de reglement : "
                "1 signifie facture encaissee, "
                "un montant signifie montant "
                "regle, une case vide signifie "
                "encore a percevoir. Les ventes "
                "ne sont jamais recomptees "
                "depuis ces onglets."
            ),
        }
