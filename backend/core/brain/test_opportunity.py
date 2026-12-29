import argparse

from backend.core.brain.opportunity_engine import OpportunityEngine
from backend.core.memory.excel_memory_builder import ExcelMemoryBuilder


def main(source_path):

    memory = ExcelMemoryBuilder(
        source_path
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
    parser = argparse.ArgumentParser()
    parser.add_argument("source_path")
    main(parser.parse_args().source_path)