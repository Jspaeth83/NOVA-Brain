"""
Lecture du referentiel de rapprochement declare dans un classeur.

Format reconnu (feuille de type "Referentiel fournisseurs") :

    Saisie / alias | Fournisseur standard
"""

import pandas as pd

from backend.core.memory.entity_registry import (
    EntityRegistry,
)


class ReferentialReader:

    SHEET_KEYWORDS = ("referentiel", "r\u00e9f\u00e9rentiel", "alias")

    ALIAS_KEYWORDS = (
        "saisie",
        "alias",
        "libelle",
        "libell\u00e9",
        "nom brut",
    )

    OFFICIAL_KEYWORDS = (
        "standard",
        "officiel",
        "canonique",
        "normalise",
        "normalis\u00e9",
    )

    def __init__(self, excel_path):

        self.excel_path = excel_path

        self.errors = []

        self.declared = 0

    def _matches(self, sheet_name):

        if not sheet_name:
            return False

        low = sheet_name.lower()

        return any(
            keyword in low
            for keyword in self.SHEET_KEYWORDS
        )

    def _columns(self, dataframe):

        alias_column = None

        official_column = None

        for column in dataframe.columns:

            low = str(column).strip().lower()

            if alias_column is None and any(
                keyword in low
                for keyword in self.ALIAS_KEYWORDS
            ):
                alias_column = column

            if official_column is None and any(
                keyword in low
                for keyword in self.OFFICIAL_KEYWORDS
            ):
                official_column = column

        return alias_column, official_column

    def load(self, registry: EntityRegistry):

        try:

            workbook = pd.ExcelFile(
                self.excel_path,
                engine="openpyxl",
            )

        except Exception as error:

            self.errors.append(str(error))

            return 0

        for sheet_name in workbook.sheet_names:

            if not self._matches(sheet_name):
                continue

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

                continue

            alias_column, official_column = self._columns(
                dataframe
            )

            if (
                alias_column is None
                or official_column is None
            ):
                continue

            rows = (
                dataframe[[alias_column, official_column]]
                .dropna(how="all")
                .to_dict("records")
            )

            self.declared += registry.load_alias_table(
                rows,
                alias_column,
                official_column,
            )

        return self.declared
