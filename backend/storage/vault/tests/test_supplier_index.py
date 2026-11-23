from backend.storage.vault.supplier_index import (
    SupplierIndex,
)


def main():

    index = SupplierIndex()

    print()
    print(
        "===== SUPPLIER INDEX ====="
    )
    print()

    print(
        f"Count : "
        f"{index.count_suppliers()}"
    )

    print()

    for supplier in (
        index.get_supplier_names()
    ):

        print(
            supplier
        )

    print()


if __name__ == "__main__":
    main()