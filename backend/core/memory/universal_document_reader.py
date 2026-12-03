"""
Lecture universelle des documents metier.

Un seul chemin pour tous les formats :

    Excel  -> feuilles lues comme matrices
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

    TEXT = (".pdf", ".docx", ".txt", ".csv")

    def __init__(self):

        self.engine = TableExtractionEngine()

        self.builder = TextTableBuilder()

        self.feeder = TableMemoryFeeder()

        self.errors: List[str] = []

        self.report: List[Dict[str, Any]] = []

    #
    # --------------------------------------------------
    # Sources tabulaires
    #

    def _excel_matrices(
        self,
        path: Path,
    ) -> List[List[List[Any]]]:

        import openpyxl

        matrices = []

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

                if len(matrix) >= 5000:
                    break

            if matrix:
                matrices.append(matrix)

        try:

            workbook.close()

        except Exception:

            pass

        return matrices

    def _csv_matrix(
        self,
        path: Path,
    ) -> List[List[List[Any]]]:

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

                matrix = [
                    list(row)
                    for row in reader
                ]

        except Exception as error:

            self.errors.append(
                f"{path.name} : {error}"
            )

            return []

        return [matrix] if matrix else []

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

    def _text_matrices(
        self,
        text: str,
    ) -> List[List[List[Any]]]:

        return self.builder.candidate_blocks(
            text
        )

    #
    # --------------------------------------------------
    # Lecture d'un document
    #

    def read(
        self,
        path: Path,
        content: str = "",
    ) -> int:

        extension = path.suffix.lower()

        if extension in self.EXCEL:

            matrices = self._excel_matrices(
                path
            )

        elif extension == ".csv":

            matrices = self._csv_matrix(path)

        elif extension in self.TEXT:

            matrices = self._text_matrices(
                content
            )

        else:

            return 0

        found = 0

        for matrix in matrices:

            rows = self.engine.analyze(
                matrix,
                str(path),
            )

            if not rows:
                continue

            result = self.feeder.feed(
                memory_placeholder := None,
                [],
            ) if False else None

            found += len(rows)

            self.report.append(
                {
                    "document": path.name,
                    "roles": sorted(
                        self.engine.mapping
                    ),
                    "rows": len(rows),
                    "_rows": rows,
                }
            )

        return found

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

            extension = (
                path.suffix.lower()
            )

            if extension in self.EXCEL:

                matrices = self._excel_matrices(
                    path
                )

            elif extension == ".csv":

                matrices = self._csv_matrix(
                    path
                )

            elif extension in self.TEXT:

                matrices = self._text_matrices(
                    document.content or ""
                )

            else:

                continue

            for matrix in matrices:

                rows = self.engine.analyze(
                    matrix,
                    str(path),
                )

                if not rows:
                    continue

                self.feeder.feed(
                    memory,
                    rows,
                )

                self.report.append(
                    {
                        "document": (
                            path.name
                        ),
                        "roles": sorted(
                            self.engine.mapping
                        ),
                        "rows": len(rows),
                    }
                )

        memory.recompute_totals()

        return self.feeder.report()
