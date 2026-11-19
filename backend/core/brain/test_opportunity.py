from backend.core.brain.opportunity_engine import OpportunityEngine
from backend.core.memory.excel_memory_builder import ExcelMemoryBuilder


EXCEL_PATH = (
    r"C:\Users\jerom\OneDrive\Desktop"
    r"\Nova Distribution\Budget\budget final.xlsx"
)


def main():

    memory = ExcelMemoryBuilder(
        EXCEL_PATH
    ).build()

    engine = OpportunityEngine()

    print()
    print("===== TOP OPPORTUNITÉS CLIENTS =====")
    print()

    top_clients = engine.top_clients(
        memory.opportunities,
        limit=10,
    )

    for item in top_clients:

        print(
            f"{item['client']} "
            f"→ {item['revenue']:.2f} € "
            f"({item['action']})"
        )

    print()
    print(
        "===== TOP OPPORTUNITÉS FOURNISSEURS ====="
    )
    print()

    top_suppliers = (
        engine.top_suppliers(
            memory.opportunities,
            limit=10,
        )
    )

    for item in top_suppliers:

        print(
            f"{item['supplier']} "
            f"→ {item['revenue']:.2f} € "
            f"({item['action']})"
        )

    print()


if __name__ == "__main__":
    main()