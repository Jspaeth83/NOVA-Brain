from pprint import pprint

from backend.core.brain.nova_brain import NovaBrain
from backend.core.memory.excel_memory_builder import (
    ExcelMemoryBuilder,
)


EXCEL_PATH = (
    r"C:\Users\jerom\OneDrive\Desktop"
    r"\Nova Distribution\Budget\budget final.xlsx"
)


def main():

    memory = ExcelMemoryBuilder(
        EXCEL_PATH
    ).build()

    brain = NovaBrain()

    analysis = brain.analyze(
        memory
    )

    print()
    print(
        "===== NOVA BRAIN ANALYSIS ====="
    )
    print()

    print(
        f"Clients : "
        f"{analysis['clients']}"
    )

    print(
        f"Fournisseurs : "
        f"{analysis['suppliers']}"
    )

    print(
        f"Opportunités : "
        f"{analysis['opportunities']}"
    )

    print(
        f"CA total : "
        f"{analysis['total_revenue']:.2f} €"
    )

    print(
        f"Commissions : "
        f"{analysis['total_commission']:.2f} €"
    )

    print()
    print("TOP CLIENTS")
    print()

    for item in analysis[
        "top_clients"
    ]:

        print(
            f"{item['name']} "
            f"→ "
            f"{item['revenue']:.2f} €"
        )

    print()
    print(
        "TOP RECOMMANDATIONS"
    )
    print()

    for item in analysis[
        "recommendations"
    ]:

        print(
            f"{item['title']}"
        )

        print(
            f"Impact : "
            f"{item['impact']:.2f} €"
        )

        print(
            f"Confiance : "
            f"{item['confidence']} %"
        )

        print(
            f"Action : "
            f"{item['action']}"
        )

        print()


if __name__ == "__main__":
    main()