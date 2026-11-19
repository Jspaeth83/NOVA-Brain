from backend.core.analytics.customer_timeline import (
    CustomerTimeline,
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

    timeline = CustomerTimeline()

    customers = timeline.analyze(
        memory.opportunities
    )

    print()
    print(
        "===== CUSTOMER TIMELINE ====="
    )
    print()

    results = sorted(
        customers.values(),
        key=lambda x: x[
            "days_since_order"
        ],
        reverse=True,
    )

    for customer in results[:15]:

        print(
            f"{customer['client']}"
        )

        print(
            f"Dernière commande : "
            f"{customer['last_order']}"
        )

        print(
            f"Jours écoulés : "
            f"{customer['days_since_order']}"
        )

        print()


if __name__ == "__main__":
    main()