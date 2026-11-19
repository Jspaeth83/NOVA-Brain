from backend.core.analytics.customer_analytics import (
    CustomerAnalytics,
)

from backend.core.analytics.client_segmentation import (
    ClientSegmentation,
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

    customers = analytics.analyze(
        memory.opportunities
    )

    segmentation = (
        ClientSegmentation()
    )

    customers = (
        segmentation.classify(
            customers
        )
    )

    print()
    print(
        "===== CLIENT SEGMENTATION ====="
    )
    print()

    for customer in customers[:15]:

        print(
            f"{customer['client']}"
        )

        print(
            f"Segment : "
            f"{customer['segment']}"
        )

        print(
            f"CA : "
            f"{customer['revenue']:.2f} €"
        )

        print(
            f"Commandes : "
            f"{customer['orders']}"
        )

        print(
            f"Ticket moyen : "
            f"{customer['average_order']:.2f} €"
        )

        print(
            f"Part du CA : "
            f"{customer['share']} %"
        )

        print()


if __name__ == "__main__":
    main()