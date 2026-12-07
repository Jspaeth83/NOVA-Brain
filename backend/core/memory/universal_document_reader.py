"""
Lecture universelle des documents metier.

PARTAGE DES RESPONSABILITES, ET C'EST LA CORRECTION DU BLOCAGE :

  CLASSEUR EXCEL : c'est SheetSelector qui decide quelles feuilles
  sont exploitables. Il connait les regles metier (une feuille de
  synthese fait reference, les onglets mensuels en sont des
  extraits, aucune ligne n'est fusionnee). La nature du FICHIER ne
  doit pas bloquer ses feuilles : un classeur nomme "budget
  final.xlsx" porte bel et bien un livre de ventes.

  PDF ET WORD : la, le classifieur s'applique. C'est son vrai
  terrain : un BL, une commande ou une facture ne doivent jamais
  produire de ligne de vente. Leur contenu est indexe, sans
  alimenter les chiffres.

  DOSSIER : la comparaison reste EXACTE. Un dossier nomme "NOVA"
  ou "Roaming" ne doit pas correspondre a un token court comme
  "ca" ou "bl" — c'est ce faux positif qui figeait l'analyse.

ORIGINE : le fournisseur est cherche dans tout le chemin, via le
referentiel de l'utilisateur (alias declares dans son classeur).
"""

from pathlib import Path
from typing import Any
from typing import Dict
from typing import List

from backend.core.memory.business_memory import (
    BusinessMemory,
)
from backend.core.memory.document_kind_classifier import (
    DocumentKindClassifier,
)
from backend.core.memory.document_origin_resolver import (
    DocumentOriginResolver,
)
from backend.core.memory.entity_registry import (
    EntityRegistry,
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

    def __init__(
        self,
        registry: EntityRegistry | None = None,
    ):

        self.engine = TableExtractionEngine()

        self.builder = TextTableBuilder()

        self.feeder = TableMemoryFeeder()

        self.selector = SheetSelector()

        self.prices = PriceListReader()

        self.origin = DocumentOriginResolver()

        self.kinds = DocumentKindClassifier()

        self.registry = (
            registry
            if registry is not None
            else EntityRegistry()
        )

        self.inspector = (
            UnreadableDocumentDetector()
        )

        self.reset()

    def reset(self) -> None:

        self.errors: List[str] = []

        self.report: List[Dict[str, Any]] = []

        self.sheet_decisions: List[
            Dict[str, Any]
        ] = []

        self.unreadable: List[
            Dict[str, Any]
        ] = []

        self.origins: List[
            Dict[str, Any]
        ] = []

        self.merges: List[
            Dict[str, str]
        ] = []

        self.pending: List[
            Dict[str, Any]
        ] = []

        self.tracked: List[
            Dict[str, Any]
        ] = []

        self.kind_counts: Dict[str, int] = {}

        self.reference_sheet = ""

        self.feeder.reset()

    #
    # --------------------------------------------------
    # Nature des documents de suivi

    def _note_kind(self, kind: str) -> None:

        self.kind_counts[kind] = (
            self.kind_counts.get(kind, 0) + 1
        )

    def _document_roots(self) -> List[Path]:

        from backend.core.storage.workspace import (
            Workspace,
        )

        try:

            return [
                Workspace.current().documents()
            ]

        except Exception:

            return []

    #
    # --------------------------------------------------
    # Excel

    def _excel_sheets(self, path: Path):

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

    def _delimiter(self, path: Path) -> str:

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

    def _csv_matrix(self, path: Path):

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
    # Rapprochement des lieux

    def _harmonize(
        self,
        rows: List[Dict[str, Any]],
    ) -> Dict[str, str]:

        if not rows:
            return {}

        names: List[str] = []

        counts: Dict[str, int] = {}

        for row in rows:

            for field in (
                "supplier",
                "house",
            ):

                value = row.get(field) or ""

                if not value:

                    continue

                names.append(value)

                counts[value] = (
                    counts.get(value, 0) + 1
                )

        if not names:
            return {}

        self.registry.add_counts(counts)

        mapping, pending = (
            self.registry.resolve_places(names)
        )

        self.pending = pending

        merged = {}

        for row in rows:

            for field in (
                "supplier",
                "house",
            ):

                value = row.get(field) or ""

                if not value:

                    continue

                resolved = mapping.get(
                    value,
                    value,
                )

                if resolved != value:

                    merged[value] = resolved

                    row[field] = resolved

        for alias, canonical in merged.items():

            if not any(
                entry["alias"] == alias
                for entry in self.merges
            ):

                self.merges.append(
                    {
                        "alias": alias,
                        "canonical": canonical,
                    }
                )

        return merged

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
        nature: str = DocumentKindClassifier.INCONNU,
        commercial: bool = True,
    ) -> int:

        if not rows:

            return 0

        merged = self._harmonize(rows)

        if commercial:

            self.feeder.feed(memory, rows)

        else:

            self.tracked.append(
                {
                    "document": document,
                    "sheet": sheet,
                    "nature": nature,
                    "rows": len(rows),
                    "supplier": (
                        rows[0].get("supplier", "")
                        if rows
                        else ""
                    ),
                }
            )

        self.report.append(
            {
                "document": document,
                "sheet": sheet,
                "kind": kind,
                "nature": nature,
                "commercial": commercial,
                "roles": sorted(
                    self.engine.mapping
                ),
                "rows": len(rows),
                "merged": len(merged),
            }
        )

        return len(rows)

    def _read_text_document(
        self,
        memory: BusinessMemory,
        path: Path,
        content: str,
        known_suppliers=None,
    ) -> None:

        origin = self.origin.resolve(
            path,
            content or "",
            known_suppliers,
            self.registry,
        )

        self.origins.append(
            {
                "document": path.name,
                "supplier": origin["supplier"],
                "house": origin["house"],
                "source": origin["source"],
            }
        )

        decision = self.kinds.classify(
            path,
            content or "",
            roots=self._document_roots(),
        )

        nature = decision["kind"]

        self._note_kind(nature)

        #
        # Une piece de suivi est indexee, jamais additionnee.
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

            for row in rows:

                if (
                    not row.get("supplier")
                    and origin["supplier"]
                ):
                    row["supplier"] = (
                        origin["supplier"]
                    )

            self._consume(
                memory,
                rows,
                path.name,
                path.name,
                "tableau",
                nature,
                decision["commercial"],
            )

        #
        # Un tarif alimente le catalogue, sans creer de vente.
        #

        if nature == DocumentKindClassifier.TARIF:

            price_rows = self.prices.read(
                content or "",
                str(path),
                supplier=origin["supplier"],
                supplier_source=origin["source"],
            )

            if price_rows:

                for row in price_rows:

                    row.pop("revenue", None)

                    row.pop("commission", None)

                before = self.feeder.products_added

                merged = self._harmonize(
                    price_rows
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
                        "nature": nature,
                        "commercial": False,
                        "roles": [
                            "product",
                            "price",
                            "supplier",
                            "house",
                        ],
                        "rows": added,
                        "merged": len(merged),
                    }
                )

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
    # Construction

    def build_into(
        self,
        memory: BusinessMemory,
        documents,
        known_suppliers=None,
    ) -> Dict[str, int]:

        for document in documents or []:

            path = Path(
                document.record.path
            )

            if not path.exists():
                continue

            extension = path.suffix.lower()

            #
            # CLASSEUR : SheetSelector fait reference. On ne lui
            # ajoute aucun filtre : c'est lui qui connait les
            # regles metier du choix de source.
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

                    self._note_kind(
                        DocumentKindClassifier.VENTES
                    )

                    self._consume(
                        memory,
                        entry["rows"],
                        path.name,
                        entry["name"],
                        "feuille",
                        DocumentKindClassifier.VENTES,
                        True,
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
            # CSV : lu comme un tableau, sans filtre de nature.
            #

            if extension in self.CSV:

                matrix = self._csv_matrix(path)

                if not matrix:
                    continue

                rows = self.engine.analyze(
                    matrix,
                    str(path),
                )

                self._note_kind(
                    DocumentKindClassifier.VENTES
                )

                self._consume(
                    memory,
                    rows,
                    path.name,
                    path.name,
                    "csv",
                    DocumentKindClassifier.VENTES,
                    True,
                )

                continue

            #
            # PDF ET WORD : le classifieur decide. Une piece de
            # suivi ne produit aucune vente.
            #

            if extension in self.TEXT:

                self._read_text_document(
                    memory,
                    path,
                    document.content or "",
                    known_suppliers,
                )

                continue

        memory.recompute_totals()

        return self.feeder.report()
