from backend.storage.vault.supplier_intelligence_snapshot import (
    SupplierIntelligenceSnapshot,
)


def main():

    snapshot = (
        SupplierIntelligenceSnapshot()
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

    result = snapshot.build(
        supplier_snapshot,
        domain_snapshot,
        price_snapshot,
    )

    print()
    print(
        "===== SUPPLIER INTELLIGENCE ====="
    )
    print()

    for key, value in result.items():

        print(
            f"{key} : {value}"
        )

    print()


if __name__ == "__main__":
    main()