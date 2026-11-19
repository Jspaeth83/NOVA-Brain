from backend.core.analytics.customer_analytics import (
    CustomerAnalytics,
)

from backend.core.analytics.client_segmentation import (
    ClientSegmentation,
)

from backend.core.analytics.customer_timeline import (
    CustomerTimeline,
)

from backend.core.analytics.nova_score import (
    NovaScore,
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
    segmentation = ClientSegmentation()
    timeline = CustomerTimeline()
    scorer = NovaScore()

    customers = analytics.analyze(
        memory.opportunities
    )

    customers = segmentation.classify(
        customers
    )

    timeline_data = timeline.analyze(
        memory.opportunities
    )

    scores = []

    for customer in customers:

        client = customer["client"]

        days_since = (
            timeline_data.get(
                client,
                {},
            ).get(
                "days_since_order",
                999,
            )
        )

        nova_score = (
            scorer.calculate(
                customer,
                days_since,
            )
        )

        scores.append(
            {
                "client": client,
                "score": nova_score,
                "segment": customer[
                    "segment"
                ],
                "revenue": customer[
                    "revenue"
                ],
                "days_since": (
                    days_since
                ),
            }
        )

    scores.sort(
        key=lambda x: x["score"],
        reverse=True,
    )

    print()
    print("===== NOVA SCORE =====")
    print()

    for item in scores[:15]:

        print(
            f"{item['client']}"
        )

        print(
            f"Score : "
            f"{item['score']}/100"
        )

        print(
            f"Segment : "
            f"{item['segment']}"
        )

        print(
            f"CA : "
            f"{item['revenue']:.2f} €"
        )

        print(
            f"Jours sans commande : "
            f"{item['days_since']}"
        )

        print()


if __name__ == "__main__":
    main()