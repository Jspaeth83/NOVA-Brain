from backend.core.brain.nova_brain import (
    NovaBrain,
)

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
        "===== NOVA BRAIN DECISION CENTER ====="
    )
    print()

    print(
        f"Clients : {analysis['clients']}"
    )

    print(
        f"Fournisseurs : {analysis['suppliers']}"
    )

    print(
        f"CA : {analysis['revenue']:.2f} €"
    )

    print(
        f"Commissions : "
        f"{analysis['commission']:.2f} €"
    )

    print()
    print(
        "===== ACTIONS PRIORITAIRES ====="
    )
    print()

    for action in analysis["actions"]:

        print(
            f"Client : "
            f"{action['client']}"
        )

        print(
            f"Segment : "
            f"{action['segment']}"
        )

        print(
            f"Jours sans commande : "
            f"{action['days_since']}"
        )

        print(
            f"Priorité : "
            f"{action['priority']}"
        )

        print(
            f"Action : "
            f"{action['action']}"
        )

        print(
            f"CA : "
            f"{action['revenue']:.2f} €"
        )

        print()


if __name__ == "__main__":
    main()