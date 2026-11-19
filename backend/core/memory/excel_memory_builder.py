import pandas as pd

from backend.core.memory.business_memory import BusinessMemory


class ExcelMemoryBuilder:

    MAIN_SHEET = "Commissions sur CA par fourniss"

    def __init__(self, excel_path: str):
        self.excel_path = excel_path

    def build(self) -> BusinessMemory:

        memory = BusinessMemory()

        dataframe = pd.read_excel(
            self.excel_path,
            sheet_name=self.MAIN_SHEET,
        )

        clients = set()
        suppliers = set()

        total_revenue = 0.0
        total_commission = 0.0

        for _, row in dataframe.iterrows():

            client = str(
                row.get("Client", "")
            ).strip()

            supplier = str(
                row.get("Fournisseur", "")
            ).strip()

            revenue = float(
                row.get("CA brut (€)", 0) or 0
            )

            commission = float(
                row.get("Commission (€)", 0) or 0
            )

            date = str(
                row.get(
                    "Date de commande",
                    ""
                )
            )

            memory.add_opportunity(
                {
                    "client": client,
                    "supplier": supplier,
                    "revenue": revenue,
                    "commission": commission,
                    "date": date,
                }
            )

            if client and client not in clients:
                clients.add(client)

                memory.add_client(
                    {
                        "name": client
                    }
                )

            if supplier and supplier not in suppliers:
                suppliers.add(supplier)

                memory.add_supplier(
                    {
                        "name": supplier
                    }
                )

            total_revenue += revenue
            total_commission += commission

        memory.total_revenue = round(
            total_revenue,
            2,
        )

        memory.total_commission = round(
            total_commission,
            2,
        )

        return memory


if __name__ == "__main__":

    excel_path = input(
        "Chemin du fichier Excel : "
    ).strip()

    builder = ExcelMemoryBuilder(
        excel_path
    )

    memory = builder.build()

    print()
    print("===== NOVA BRAIN MEMORY =====")
    print()

    print(
        f"Clients : {len(memory.clients)}"
    )

    print(
        f"Fournisseurs : {len(memory.suppliers)}"
    )

    print(
        f"Opportunités : {len(memory.opportunities)}"
    )

    print(
        f"CA total : {memory.total_revenue:.2f} €"
    )

    print(
        f"Commissions : {memory.total_commission:.2f} €"
    )

    print()