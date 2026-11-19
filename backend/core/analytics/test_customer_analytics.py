from backend.core.analytics.customer_analytics import (
    CustomerAnalytics,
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

    analytics = CustomerAnalytics()

    clients = analytics.analyze(
        memory.opportunities
    )

    print()
    print(
        "===== CUSTOMER ANALYTICS ====="
    )
    print()

    for client in clients[:10]:

        print(
            f"{client['client']}"
        )

        print(
            f"CA : "
            f"{client['revenue']:.2f} €"
        )

        print(
            f"Commandes : "
            f"{client['orders']}"
        )

        print(
            f"Ticket moyen : "
            f"{client['average_order']:.2f} €"
        )

        print(
            f"Part du CA : "
            f"{client['share']} %"
        )

        print()


if __name__ == "__main__":
    main()