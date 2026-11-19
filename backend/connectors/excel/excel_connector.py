from pathlib import Path

import pandas as pd


class ExcelConnector:
    """
    Connecteur Excel NOVA Brain.
    Charge un fichier Excel et retourne les feuilles disponibles.
    """

    def __init__(self, file_path: str):
        self.file_path = Path(file_path)

    def exists(self) -> bool:
        return self.file_path.exists()

    def get_sheet_names(self):

        if not self.exists():
            raise FileNotFoundError(
                f"Fichier introuvable : {self.file_path}"
            )

        workbook = pd.ExcelFile(self.file_path)

        return workbook.sheet_names


if __name__ == "__main__":

    excel_path = input(
        "Chemin du fichier Excel : "
    ).strip()

    connector = ExcelConnector(excel_path)

    try:
        sheets = connector.get_sheet_names()

        print()
        print("===== NOVA BRAIN EXCEL =====")
        print()

        for sheet in sheets:
            print(f"- {sheet}")

        print()

    except Exception as error:
        print()
        print("ERREUR")
        print(error)
        print()