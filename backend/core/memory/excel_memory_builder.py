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
            "ca brut (eur)",
            "ca brut (\u20ac)",
            "ca",
            "chiffre d'affaires",
            "ca ht",
        ),
        "commission": (
            "commission",
            "commissions",
            "commission (\u20ac)",
        ),
        "period": (
            "mois",
            "periode",
            "date",
            "annee",
        ),
    }

    def __init__(
        self,
        excel_path: str,
    ):

        self.excel_path = excel_path

        self.errors = []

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

        if (
            "client" not in mapping
            and "supplier" not in mapping
        ):

            self.errors.append(
                f"{sheet_name} : ni colonne "
                "Client ni colonne Fournisseur"
            )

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

            period = self._text(
                row.get(
                    mapping.get("period", "")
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
                    period=period,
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

            return 0.0
