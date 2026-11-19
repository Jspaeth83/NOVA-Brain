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

from backend.core.brain.action_planner import (
    ActionPlanner,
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
    planner = ActionPlanner()

    customers = analytics.analyze(
        memory.opportunities
    )

    customers = segmentation.classify(
        customers
    )

    timeline_data = timeline.analyze(
        memory.opportunities
    )

    scored_customers = []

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

        score = scorer.calculate(
            customer,
            days_since,
        )

        scored_customers.append(
            {
                **customer,
                "score": score,
                "days_since": (
                    days_since
                ),
            }
        )

    actions = planner.build_actions(
        scored_customers
    )

    print()
    print(
        "===== ACTION PLANNER ====="
    )
    print()

    for action in actions[:15]:

        print(
            f"Client : "
            f"{action['client']}"
        )

        print(
            f"Priorité : "
            f"{action['priority']}"
        )

        print(
            f"Action : "
            f"{action['title']}"
        )

        print(
            f"Raison : "
            f"{action['reason']}"
        )

        print(
            f"Impact estimé : "
            f"{action['impact']:.2f} €"
        )

        print()


if __name__ == "__main__":
    main()