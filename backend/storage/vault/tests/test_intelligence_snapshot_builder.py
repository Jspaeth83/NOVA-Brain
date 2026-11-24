from backend.storage.vault.intelligence_snapshot_builder import (
    IntelligenceSnapshotBuilder,
)


def main():

    builder = (
        IntelligenceSnapshotBuilder()
    )

    supplier_snapshot = {
        "supplier": "GSA",
        "pdf_count": 2,
        "products_count": 4,
        "contacts_count": 2,
        "years_count": 8,
        "products": [
            "Domaine des Pierres Blanches",
            "Saint-Pourçain Blanc",
            "Saint-Pourçain Rosé",
            "Saint-Pourçain Rouge",
        ],
        "emails": [
            "arnaud.pierre@gsa88.fr",
            "david.vaxelaire@gsa88.fr",
        ],
        "years": [
            "2019",
            "2020",
            "2021",
            "2022",
            "2023",
            "2024",
            "2025",
            "2026",
        ],
    }

    domain_snapshot = {
        "domains_count": 1,
        "domains": [
            "CAVE DE SAINT POURCAIN"
        ],
    }

    price_snapshot = {
        "prices_count": 8,
        "prices": [
            "4,40",
            "4,60",
            "4,80",
            "5,25",
            "5,35",
            "5,50",
            "5,90",
            "11,40",
        ],
    }

    result = builder.build(
        supplier_snapshot,
        domain_snapshot,
        price_snapshot,
    )

    print()
    print(
        "===== INTELLIGENCE SNAPSHOT ====="
    )
    print()

    for key, value in result.items():

        print(
            f"{key} : {value}"
        )

    print()


if __name__ == "__main__":
    main()