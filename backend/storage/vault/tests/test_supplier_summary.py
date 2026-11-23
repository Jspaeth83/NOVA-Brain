from backend.storage.vault.supplier_summary import (
    SupplierSummary,
)


def main():

    summary = (
        SupplierSummary()
    )

    result = (
        summary.build(
            "GSA"
        )
    )

    print()
    print(
        "===== SUPPLIER SUMMARY ====="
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