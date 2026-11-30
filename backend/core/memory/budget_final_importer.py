from pathlib import Path

import pandas as pd

from backend.core.memory.business_memory import (
    BusinessMemory,
)


class BudgetFinalImporter:

    def supports(
        self,
        document,
    ) -> bool:

        filename = (
            document.record.document or ""
        ).lower()

        extension = (
            document.record.extension or ""
        ).lower()

        return (
            "budget" in filename
            and extension == ".xlsx"
        )

    def populate(
        self,
        memory: BusinessMemory,
        documents,
    ) -> BusinessMemory:

        for document in documents:

            if not self.supports(
                document
            ):
                continue

            workbook_path = (
                Path(
                    document.record.path
                )
            )

            if not workbook_path.exists():
                continue

            self._load_clients(
                memory,
                workbook_path,
            )

            self._load_suppliers(
                memory,
                workbook_path,
            )

        return memory

    def _load_clients(
        self,
        memory: BusinessMemory,
        workbook_path: Path,
    ):

        try:

            dataframe = pd.read_excel(
                workbook_path,
                sheet_name="Clients",
                engine="openpyxl",
            )

            existing = {
                c.get("name", "").lower()
                for c in memory.clients
            }

            for value in (
                dataframe.iloc[:, 0]
                .dropna()
                .tolist()
            ):

                name = str(value).strip()

                if not name:
                    continue

                if (
                    name.lower()
                    in existing
                ):
                    continue

                memory.add_client(
                    {
                        "name": name,
                        "source": (
                            "budget_final"
                        ),
                    }
                )

        except Exception:
            pass

    def _load_suppliers(
        self,
        memory: BusinessMemory,
        workbook_path: Path,
    ):

        try:

            workbook = pd.ExcelFile(
                workbook_path,
                engine="openpyxl",
            )

            existing = {
                s.get("name", "").lower()
                for s in memory.suppliers
            }

            for sheet_name in (
                workbook.sheet_names
            ):

                if (
                    "commission"
                    not in sheet_name.lower()
                ):
                    continue

                dataframe = pd.read_excel(
                    workbook_path,
                    sheet_name=sheet_name,
                    engine="openpyxl",
                )

                for value in (
                    dataframe.iloc[:, 0]
                    .dropna()
                    .tolist()
                ):

                    supplier = (
                        str(value).strip()
                    )

                    if not supplier:
                        continue

                    if (
                        supplier.lower()
                        in existing
                    ):
                        continue

                    memory.add_supplier(
                        {
                            "name": supplier,
                            "source": (
                                "budget_final"
                            ),
                        }
                    )

        except Exception:
            pass