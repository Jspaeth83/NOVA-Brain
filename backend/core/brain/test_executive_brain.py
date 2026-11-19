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
        "===================================="
    )
    print(
        "      NOVA BRAIN EXECUTIVE"
    )
    print(
        "===================================="
    )
    print()

    resume = analysis[
        "resume_executif"
    ]

    print(
        f"Clients : "
        f"{resume['clients']}"
    )

    print(
        f"Fournisseurs : "
        f"{resume['suppliers']}"
    )

    print(
        f"Opportunités : "
        f"{resume['opportunities']}"
    )

    print(
        f"CA : "
        f"{resume['revenue']:.2f} €"
    )

    print(
        f"Commissions : "
        f"{resume['commission']:.2f} €"
    )

    print()

    print(
        "========= PRIORITÉ N°1 ========="
    )
    print()

    p1 = analysis["priorite_1"]

    if p1:

        print(
            f"Client : "
            f"{p1['client']}"
        )

        print(
            f"Priorité : "
            f"{p1['priority']}"
        )

        print(
            f"Action : "
            f"{p1['title']}"
        )

        print(
            f"Raison : "
            f"{p1['reason']}"
        )

        print(
            f"Impact : "
            f"{p1['impact']:.2f} €"
        )

    print()
    print(
        "===== ACTIONS DE LA SEMAINE ====="
    )
    print()

    for action in analysis[
        "actions_semaine"
    ][:10]:

        print(
            f"{action['client']}"
        )

        print(
            f"→ {action['priority']}"
        )

        print(
            f"→ {action['reason']}"
        )

        print(
            f"→ Impact : "
            f"{action['impact']:.2f} €"
        )

        print()

    print(
        "===== CLIENTS À RISQUE ====="
    )
    print()

    for client in analysis[
        "clients_risque"
    ][:10]:

        print(
            f"{client['client']}"
        )

        print(
            f"→ {client['days_since']} "
            f"jours"
        )

        print()

    print(
        "===== CLIENTS À POTENTIEL ====="
    )
    print()

    for client in analysis[
        "clients_potentiel"
    ][:10]:

        print(
            f"{client['client']}"
        )

        print(
            f"→ Score : "
            f"{client['score']}"
        )

        print()


if __name__ == "__main__":
    main()
