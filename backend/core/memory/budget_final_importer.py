from pathlib import Path

import pandas as pd

from backend.core.memory.business_memory import (
    BusinessMemory,
)
from backend.core.memory.sales_transaction import (
    SalesTransaction,
)


class BudgetFinalImporter:

    def supports(
        self,
        document,
    ) -> bool:

        filename = str(
            getattr(
                document.record,
                "document",
                "",
            )
            or ""
        ).lower()

        extension = str(
            getattr(
                document.record,
                "extension",
                "",
            )
            or ""
        ).lower()

        return (
            "budget" in filename
            and extension in (".xlsx", ".xlsm")
        )

    def populate(
        self,
        memory: BusinessMemory,
        documents,
    ) -> BusinessMemory:

        for document in documents or []:

            if not self.supports(document):
                continue

            path = Path(
                document.record.path
            )

            if not path.exists():
                continue

            self._load_sheets(
                memory,
                path,
            )

        memory.recompute_totals()

        return memory

    def _load_sheets(
        self,
        memory: BusinessMemory,
        workbook_path: Path,
    ) -> None:

        try:

            workbook = pd.ExcelFile(
                workbook_path,
                engine="openpyxl",
            )

        except Exception:
            return

        for sheet_name in workbook.sheet_names:

            normalized = sheet_name.lower()

            if "client" not in normalized:
                if "commission" not in normalized:
                    continue

            try:

                dataframe = pd.read_excel(
                    workbook,
                    sheet_name=sheet_name,
                    engine="openpyxl",
                    dtype=object,
                )

            except Exception:
                continue

            if dataframe.empty:
                continue

            column = dataframe.columns[0]

            for value in (
                dataframe[column]
                .dropna()
                .tolist()
            ):

                name = str(value).strip()

                if not name:
                    continue

                if name.lower() in (
                    "nan",
                    "none",
                    "nat",
                ):
                    continue

                if "client" in normalized:

                    memory.add_client(
                        {
                            "name": name,
                            "source": (
                                "budget_final"
                            ),
                        }
                    )

                if "commission" in normalized:

                    memory.add_supplier(
                        {
                            "name": name,
                            "source": (
                                "budget_final"
                            ),
                        }
                    )
