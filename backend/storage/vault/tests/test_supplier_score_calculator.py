from backend.storage.vault.supplier_score_calculator import (
    SupplierScoreCalculator,
)


def main():

    calculator = (
        SupplierScoreCalculator()
    )

    supplier_card = {
        "supplier_name": "GSA",
        "documents": 2,
        "products": [
            "Saint-Pourçain AOC",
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

    result = (
        calculator.calculate(
            supplier_card
        )
    )

    print()
    print(
        "===== SUPPLIER SCORE ====="
    )
    print()

    for key, value in (
        result.items()
    ):

        print(
            f"{key} : {value}"
        )

    print()


if __name__ == "__main__":
    main()