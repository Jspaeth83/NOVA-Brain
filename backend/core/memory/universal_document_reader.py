"""
Lecture universelle des documents metier.

Un seul chemin pour tous les formats :

    Excel  -> une feuille de reference, choisie par SheetSelector
    CSV    -> lignes lues comme matrice
    PDF    -> texte extrait puis tableau reconstruit
    Word   -> texte extrait puis tableau reconstruit

Le role de chaque colonne est deduit du sens de son en-tete, sans
connaitre aucun nom propre. Chaque ligne reconnue est rangee dans
la memoire selon son contenu (vente ou produit).

Aucune donnee n'est inventee : un document dont rien de tabulaire
n'est reconnu ne produit rien, et l'erreur est tracee.
"""

from pathlib import Path
from typing import Any
from typing import Dict
from typing import List

from backend.core.memory.business_memory import (
    BusinessMemory,
)
from backend.core.memory.sheet_selector import (
    SheetSelector,
)
from backend.core.memory.table_extraction_engine import (
    TableExtractionEngine,
)
from backend.core.memory.table_memory_feeder import (
    TableMemoryFeeder,
)
from backend.core.memory.text_table_builder import (
    TextTableBuilder,
)


class UniversalDocumentReader:

    EXCEL = (".xlsx", ".xlsm")

    CSV = (".csv",)

    TEXT = (".pdf", ".docx", ".txt")

    MAX_ROWS = 5000

    def __init__(self):

        self.engine = TableExtractionEngine()

        self.builder = TextTableBuilder()

        self.feeder = TableMemoryFeeder()

        self.selector = SheetSelector()

        self.errors: List[str] = []

        self.report: List[Dict[str, Any]] = []

        self.sheet_decisions: List[
            Dict[str, Any]
        ] = []

        self.reference_sheet = ""

    #
    # --------------------------------------------------
    # Excel : lecture de chaque feuille, puis selection

    def _excel_sheets(
        self,
        path: Path,
    ) -> List[Dict[str, Any]]:

        import openpyxl

        sheets: List[Dict[str, Any]] = []

        try:

            workbook = openpyxl.load_workbook(
                str(path),
                read_only=True,
                data_only=True,
            )

        except Exception as error:

            self.errors.append(
                f"{path.name} : {error}"
            )

            return []

        for sheet in workbook.sheetnames:

            worksheet = workbook[sheet]

            matrix = []

            for row in worksheet.iter_rows(
                values_only=True
            ):

                matrix.append(list(row))

                if len(matrix) >= self.MAX_ROWS:
                    break

            if not matrix:
                continue

            rows = self.engine.analyze(
                matrix,
                str(path),
            )

            summary = self.engine.summary()

            if not rows:

                if summary["cross_table"]:

                    self.errors.append(
                        f"{sheet} : tableau croise, "
                        "pas une liste de ventes"
                    )

                continue

            sheets.append(
                {
                    "name": sheet,
                    "rows": rows,
                    "roles": summary["roles"],
                }
            )

        try:

            workbook.close()

        except Exception:

            pass

        return sheets

    #
    # --------------------------------------------------
    # CSV

    def _delimiter(
        self,
        path: Path,
    ) -> str:

        try:

            sample = path.read_text(
                encoding="utf-8-sig",
                errors="replace",
            )[:2000]

        except Exception:

            return ";"

        counts = {
            ";": sample.count(";"),
            ",": sample.count(","),
            "\t": sample.count("\t"),
        }

        return max(
            counts.items(),
            key=lambda item: item[1],
        )[0]

    def _csv_matrix(
        self,
        path: Path,
    ) -> List[List[Any]]:

        import csv

        try:

            with open(
                path,
                "r",
                encoding="utf-8-sig",
                errors="replace",
                newline="",
            ) as handle:

                reader = csv.reader(
                    handle,
                    delimiter=self._delimiter(
                        path
                    ),
                )

                return [
                    list(row)
                    for row in reader
                ]

        except Exception as error:

            self.errors.append(
                f"{path.name} : {error}"
            )

            return []

    #
    # --------------------------------------------------
    # Traitement d'une liste de lignes

    def _consume(
        self,
        memory: BusinessMemory,
        rows: List[Dict[str, Any]],
        document: str,
        sheet: str,
    ) -> int:

        if not rows:
            return 0

        self.feeder.feed(
            memory,
            rows,
        )

        self.report.append(
            {
                "document": document,
                "sheet": sheet,
                "roles": sorted(
                    self.engine.mapping
                ),
                "rows": len(rows),
            }
        )

        return len(rows)

    #
    # --------------------------------------------------
    # Construction de la memoire

    def build_into(
        self,
        memory: BusinessMemory,
        documents,
    ) -> Dict[str, int]:

        for document in documents or []:

            path = Path(
                document.record.path
            )

            if not path.exists():
                continue

            extension = path.suffix.lower()

            #
            # Excel : une seule feuille de reference
            #

            if extension in self.EXCEL:

                sheets = self._excel_sheets(
                    path
                )

                if not sheets:
                    continue

                decision = self.selector.select(
                    sheets
                )

                self.reference_sheet = (
                    decision["reference"]
                )

                self.sheet_decisions = (
                    decision["skipped"]
                )

                for entry in decision["kept"]:

                    self._consume(
                        memory,
                        entry["rows"],
                        path.name,
                        entry["name"],
                    )

                for entry in decision[
                    "skipped"
                ]:

                    self.errors.append(
                        f"{entry['name']} non "
                        f"lue : {entry['reason']}"
                    )

                continue

            #
            # CSV : matrice unique
            #

            if extension in self.CSV:

                matrix = self._csv_matrix(path)

                if not matrix:
                    continue

                rows = self.engine.analyze(
                    matrix,
                    str(path),
                )

                self._consume(
                    memory,
                    rows,
                    path.name,
                    path.name,
                )

                continue

            #
            # PDF, Word, texte : tableaux reconstruits
            #

            if extension in self.TEXT:

                for block in (
                    self.builder.candidate_blocks(
                        document.content or ""
                    )
                ):

                    rows = self.engine.analyze(
                        block,
                        str(path),
                    )

                    self._consume(
                        memory,
                        rows,
                        path.name,
                        path.name,
                    )

                continue

        memory.recompute_totals()

        return self.feeder.report()
