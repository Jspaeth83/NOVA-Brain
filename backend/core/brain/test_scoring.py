from backend.core.brain.scoring_engine import ScoringEngine
from backend.core.memory.excel_memory_builder import ExcelMemoryBuilder


EXCEL_PATH = (
    r"C:\Users\jerom\OneDrive\Desktop"
    r"\Nova Distribution\Budget\budget final.xlsx"
)


def main():

    builder = ExcelMemoryBuilder(
        EXCEL_PATH
    )

    memory = builder.build()

    scoring = ScoringEngine()

    clients = scoring.score_clients(
        memory.opportunities
    )

    suppliers = scoring.score_suppliers(
        memory.opportunities
    )

    print()
    print("===== TOP 10 CLIENTS =====")
    print()

    for client in clients[:10]:

        print(
            f"{client['name']} "
            f"→ {client['revenue']:.2f} €"
        )

    print()
    print("===== TOP 10 FOURNISSEURS =====")
    print()

    for supplier in suppliers[:10]:

        print(
            f"{supplier['name']} "
            f"→ {supplier['revenue']:.2f} €"
        )

    print()


if __name__ == "__main__":
    main()