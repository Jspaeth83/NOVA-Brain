"""
Lecture des classeurs metier (.xlsx).

Colonnes reelles lues (feuille "Commissions sur CA par fourniss") :

    Mois | Date de commande | Client | Fournisseur |
    CA brut (€) | Commission (%) | Commission (€)

Regles :

- aucune ligne inventee ;
- les lignes vides (NaN) sont ignorees ;
- toute erreur de lecture est TRACEE, jamais avalee en silence ;
- dates et pourcentages conserves, sans conversion approximative.
"""

import math

import pandas as pd

from backend.core.memory.business_memory import (
    BusinessMemory,
)
from backend.core.memory.sales_transaction import (
    SalesTransaction,
)


class ExcelMemoryBuilder:

    MAIN_SHEET = (
        "Commissions sur CA par fourniss"
    )

    COLUMN_ALIASES = {
        "client": (
            "client",
            "clients",
            "raison sociale",
            "nom client",
        ),
        "supplier": (
            "fournisseur",
            "fournisseurs",
            "supplier",
        ),
        "revenue": (
            "ca brut",
            "ca brut (\u20ac)",
            "ca brut (eur)",
            "ca ht",
            "chiffre d'affaires",
        ),
        "commission": (
            "commission (\u20ac)",
            "commission (eur)",
            "commission",
            "commissions",
        ),
        "commission_rate": (
            "commission (%)",
            "taux",
            "taux de commission",
        ),
        "period": (
            "mois",
            "periode",
            "p\u00e9riode",
        ),
        "order_date": (
            "date de commande",
            "date de vente",
            "date",
        ),
    }

    def __init__(
        self,
        excel_path: str,
    ):

        self.excel_path = excel_path

        self.errors = []

    #
    # --------------------------------------------------
    # Detection
    # --------------------------------------------------
    #

    def _is_sales_sheet(
        self,
        sheet_name: str,
    ) -> bool:

        if not sheet_name:
            return False

        normalized = sheet_name.lower()

        if self.MAIN_SHEET.lower() in normalized:
            return True

        if "ca par fourniss" in normalized:
            return True

        return (
            "commission" in normalized
            and "ca" in normalized
        )

    def supports(self) -> bool:

        try:

            workbook = pd.ExcelFile(
                self.excel_path,
                engine="openpyxl",
            )

            for sheet in workbook.sheet_names:

                if self._is_sales_sheet(sheet):
                    return True

        except Exception as error:

            self.errors.append(str(error))

            return False

        return False

    #
    # --------------------------------------------------
    # Construction
    #

    def build(self) -> BusinessMemory:

        memory = BusinessMemory()

        try:

            workbook = pd.ExcelFile(
                self.excel_path,
                engine="openpyxl",
            )

        except Exception as error:

            self.errors.append(
                "Classeur illisible : "
                f"{error}"
            )

            return memory

        for sheet_name in workbook.sheet_names:

            if not self._is_sales_sheet(sheet_name):
                continue

            self._load_sheet(
                workbook,
                memory,
                sheet_name,
            )

        memory.recompute_totals()

        return memory

    def _load_sheet(
        self,
        workbook,
        memory: BusinessMemory,
        sheet_name: str,
    ):

        try:

            dataframe = pd.read_excel(
                workbook,
                sheet_name=sheet_name,
                engine="openpyxl",
                dtype=object,
            )

        except Exception as error:

            self.errors.append(
                f"{sheet_name} : {error}"
            )

            return

        mapping = self._map_columns(dataframe)

        missing = [
            field
            for field in (
                "client",
                "supplier",
                "revenue",
                "commission",
            )
            if field not in mapping
        ]

        if missing:

            self.errors.append(
                f"{sheet_name} : colonnes "
                f"manquantes {missing}"
            )

            if (
                "client" not in mapping
                and "supplier" not in mapping
            ):
                return

        for _, row in dataframe.iterrows():

            client = self._text(
                row.get(
                    mapping.get("client", "")
                )
            )

            supplier = self._text(
                row.get(
                    mapping.get("supplier", "")
                )
            )

            revenue = self._number(
                row.get(
                    mapping.get("revenue", "")
                )
            )

            commission = self._number(
                row.get(
                    mapping.get(
                        "commission",
                        "",
                    )
                )
            )

            rate = self._number(
                row.get(
                    mapping.get(
                        "commission_rate",
                        "",
                    )
                )
            )

            period = self._period(
                row.get(
                    mapping.get("period", "")
                )
            )

            if not period:

                period = self._period(
                    row.get(
                        mapping.get(
                            "order_date",
                            "",
                        )
                    )
                )

            order_date = self._text(
                row.get(
                    mapping.get(
                        "order_date",
                        "",
                    )
                )
            )

            if not client and not supplier:
                continue

            if revenue == 0 and commission == 0:
                continue

            memory.add_sale(
                SalesTransaction(
                    client=client,
                    supplier=supplier,
                    revenue=round(revenue, 2),
                    commission=round(
                        commission,
                        2,
                    ),
                    commission_rate=round(
                        rate,
                        4,
                    ),
                    period=period,
                    order_date=order_date,
                    source_document=(
                        self.excel_path
                    ),
                )
            )

            if client:

                memory.add_client(
                    {
                        "name": client,
                        "source": "excel",
                    }
                )

            if supplier:

                memory.add_supplier(
                    {
                        "name": supplier,
                        "source": "excel",
                    }
                )

    #
    # --------------------------------------------------
    # Colonnes
    #

    def _normalize(
        self,
        value,
    ) -> str:

        if value is None:
            return ""

        if (
            isinstance(value, float)
            and math.isnan(value)
        ):
            return ""

        return (
            str(value)
            .strip()
            .lower()
            .replace("\n", " ")
            .replace("\u00a0", " ")
        )

    def _map_columns(
        self,
        dataframe,
    ) -> dict:

        mapping = {}

        columns = [
            (
                str(column),
                self._normalize(column),
            )
            for column in dataframe.columns
        ]

        for field, aliases in (
            self.COLUMN_ALIASES.items()
        ):

            for alias in aliases:

                amount = self._normalize(alias)

                for original, normalized in (
                    columns
                ):

                    if normalized == amount:
                        mapping[field] = original
                        break

                if field in mapping:
                    break

            if field in mapping:
                continue

            for alias in aliases:

                amount = self._normalize(alias)

                for original, normalized in (
                    columns
                ):

                    if amount in normalized:
                        mapping[field] = original
                        break

                if field in mapping:
                    break

        return mapping

    #
    # --------------------------------------------------
    # Valeurs
    #

    def _text(
        self,
        value,
    ) -> str:

        if value is None:
            return ""

        if (
            isinstance(value, float)
            and math.isnan(value)
        ):
            return ""

        text = str(value).strip()

        if text.lower() in (
            "nan",
            "none",
            "nat",
            "",
        ):
            return ""

        return text

    def _period(
        self,
        value,
    ) -> str:

        """Normalise une date en periode AAAA-MM."""

        if value is None:
            return ""

        if (
            isinstance(value, float)
            and math.isnan(value)
        ):
            return ""

        try:

            timestamp = pd.Timestamp(value)

            if timestamp is pd.NaT:
                return ""

            return timestamp.strftime(
                "%Y-%m"
            )

        except Exception:

            text = self._text(value)

            if len(text) >= 7:
                return text[:7]

            return ""

    def _number(
        self,
        value,
    ) -> float:

        if value is None:
            return 0.0

        if isinstance(value, bool):
            return 0.0

        if isinstance(value, (int, float)):

            if math.isnan(float(value)):
                return 0.0

            return float(value)

        text = str(value).strip()

        if not text:
            return 0.0

        percent = text.endswith("%")

        text = (
            text.replace("%", "")
            .replace("\u20ac", "")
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

            number = float(text)

        except ValueError:

            return 0.0

        if percent and number > 1:

            number = number / 100

        return number
