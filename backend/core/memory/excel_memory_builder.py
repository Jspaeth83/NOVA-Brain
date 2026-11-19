import pandas as pd

from backend.core.memory.business_memory import BusinessMemory


class ExcelMemoryBuilder:
    """
    Construit la mémoire métier NOVA Brain
    à partir du fichier Excel.
    """

    MAIN_SHEET = "Commissions sur CA par fourniss"

    def __init__(self, excel_path: str):
        self.excel_path = excel_path

    def build(self) -> BusinessMemory:

        memory = BusinessMemory()

        dataframe = pd.read_excel(
            self.excel_path,
            sheet_name=self.MAIN_SHEET,
        )

        for _, row in dataframe.iterrows():

            memory.add_opportunity(
                {
                    "client": str(
                        row.get("Client", "")
                    ),
                    "supplier": str(
                        row.get("Fournisseur", "")
                    ),
                    "revenue": float(
                        row.get("CA brut (€)", 0) or 0
                    ),
                    "commission": float(
                        row.get("Commission (€)", 0) or 0
                    ),
                    "date": str(
                        row.get(
                            "Date de commande",
                            ""
                        )
                    ),
                }
            )

        return memory


if __name__ == "__main__":

    excel_path = input(
        "Chemin du fichier Excel : "
    ).strip()

    builder = ExcelMemoryBuilder(excel_path)

    memory = builder.build()

    summary = memory.get_summary()

    print()
    print("===== NOVA BRAIN MEMORY =====")
    print()
    print(summary)
    print()