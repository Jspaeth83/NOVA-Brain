"""
Lecture universelle des documents metier.

Un seul chemin pour tous les formats :

    Excel  -> une feuille de reference, choisie par SheetSelector
    CSV    -> lignes lues comme matrice
    PDF    -> tableaux reconstruits, puis tarifs en texte libre
    Word   -> idem
    TXT    -> idem

Deux lectures complementaires sur les documents texte :

    1. les tableaux (colonnes alignees) -> ventes et produits ;
    2. les tarifs (libelle + prix en fin de ligne, fournisseur en
       titre de section) -> produits.

Un document fait uniquement d'images est SIGNALE, jamais ignore
en silence : NOVA explique pourquoi il ne peut pas le lire.
"""

from pathlib import Path
from typing import Any
from typing import Dict
from typing import List

from backend.core.memory.business_memory import (
    BusinessMemory,
)
from backend.core.memory.price_list_reader import (
    PriceListReader,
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
from backend.core.memory.unreadable_document_detector import (
    UnreadableDocumentDetector,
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

        self.prices = PriceListReader()

        self.inspector = (
            UnreadableDocumentDetector()
        )

        self.errors: List[str] = []

        self.report: List[Dict[str, Any]] = []

        self.sheet_decisions: List[
            Dict[str, Any]
        ] = []

        self.unreadable: List[
            Dict[str, Any]
        ] = []

        self.reference_sheet = ""

    #
    # --------------------------------------------------
    # Excel : lecture puis selection de la feuille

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
    # Traitement

    def _consume(
        self,
        memory: BusinessMemory,
        rows: List[Dict[str, Any]],
        document: str,
        sheet: str,
        kind: str = "tableau",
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
                "kind": kind,
                "roles": sorted(
                    self.engine.mapping
                ),
                "rows": len(rows),
            }
        )

        return len(rows)

    def _read_text_document(
        self,
        memory: BusinessMemory,
        path: Path,
        content: str,
    ) -> None:

        #
        # 1. tableaux reconstruits
        #

        for block in (
            self.builder.candidate_blocks(
                content or ""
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
                "tableau",
            )

        #
        # 2. tarifs en texte libre
        #

        price_rows = self.prices.read(
            content or "",
            str(path),
        )

        if price_rows:

            before = (
                self.feeder.products_added
            )

            self.feeder.feed(
                memory,
                price_rows,
            )

            added = (
                self.feeder.products_added
                - before
            )

            self.report.append(
                {
                    "document": path.name,
                    "sheet": "",
                    "kind": "tarif",
                    "roles": [
                        "product",
                        "price",
                        "supplier",
                    ],
                    "rows": added,
                }
            )

        #
        # 3. document illisible ?
        #

        info = self.inspector.inspect(
            path,
            content,
        )

        if not info["readable"]:

            self.unreadable.append(info)

            self.errors.append(
                f"{path.name} : "
                f"{info['reason']} "
                f"{info['advice']}"
            )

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
                        "feuille",
                    )

                for entry in decision[
                    "skipped"
                ]:

                    self.errors.append(
                        f"{entry['name']} non "
                        f"lue : {entry['reason']}"
                    )

                continue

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
                    "csv",
                )

                continue

            if extension in self.TEXT:

                self._read_text_document(
                    memory,
                    path,
                    document.content or "",
                )

                continue

        memory.recompute_totals()

        return self.feeder.report()
