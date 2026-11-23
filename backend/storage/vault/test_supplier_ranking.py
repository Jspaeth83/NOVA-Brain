from backend.storage.vault.supplier_ranking import (
    SupplierRanking,
)


def main():

    ranking = (
        SupplierRanking()
    )

    suppliers = [
        {
            "supplier": "GSA",
            "score": 72,
        },
        {
            "supplier": "Sir Chill Gin",
            "score": 88,
        },
        {
            "supplier": "DrinkSafe",
            "score": 54,
        },
    ]

    results = (
        ranking.rank(
            suppliers
        )
    )

    print()
    print(
        "===== SUPPLIER RANKING ====="
    )
    print()

    position = 1

    for supplier in results:

        print(
            f"{position}. "
            f"{supplier['supplier']} "
            f"({supplier['score']})"
        )

        position += 1

    print()


if __name__ == "__main__":
    main()