from backend.storage.vault.supplier_knowledge_aggregator import (
    SupplierKnowledgeAggregator,
)


def main():

    aggregator = (
        SupplierKnowledgeAggregator()
    )

    supplier_records = [
        {
            "emails": [
                "arnaud.pierre@gsa88.fr"
            ],
            "years": [
                "2025"
            ],
            "detected_products": [
                "Saint-Pourçain Blanc",
                "Saint-Pourçain Rouge",
            ],
        },
        {
            "emails": [
                "david.vaxelaire@gsa88.fr"
            ],
            "years": [
                "2026"
            ],
            "detected_products": [
                "Saint-Pourçain Rosé",
            ],
        },
    ]

    knowledge = (
        aggregator.aggregate(
            "GSA",
            supplier_records,
        )
    )

    print()
    print(
        "===== AGGREGATED KNOWLEDGE ====="
    )
    print()

    for key, value in (
        knowledge.items()
    ):

        print(
            f"{key} : {value}"
        )

    print()


if __name__ == "__main__":
    main()