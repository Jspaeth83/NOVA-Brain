from backend.storage.vault.supplier_knowledge_snapshot import (
    SupplierKnowledgeSnapshot,
)


def main():

    snapshot = (
        SupplierKnowledgeSnapshot()
    )

    supplier_discovery = {
        "supplier": "GSA",
        "pdf_count": 2,
        "products_count": 4,
        "products": [
            "Domaine des Pierres Blanches",
            "Saint-Pourçain Blanc",
            "Saint-Pourçain Rosé",
            "Saint-Pourçain Rouge",
        ],
    }

    contact_discovery = {
        "contacts_count": 2,
        "emails": [
            "arnaud.pierre@gsa88.fr",
            "david.vaxelaire@gsa88.fr",
        ],
    }

    year_discovery = {
        "years_count": 8,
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

    result = snapshot.build(
        supplier_discovery,
        contact_discovery,
        year_discovery,
    )

    print()
    print(
        "===== SUPPLIER KNOWLEDGE SNAPSHOT ====="
    )
    print()

    for key, value in result.items():

        print(
            f"{key} : {value}"
        )

    print()


if __name__ == "__main__":
    main()