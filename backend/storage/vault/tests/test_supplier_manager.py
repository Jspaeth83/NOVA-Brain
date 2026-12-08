from backend.storage.vault.supplier_manager import (
    SupplierManager,
)


def main():

    manager = SupplierManager()

    suppliers = [
        "GSA",
        "Sir Chill Gin",
        "DrinkSafe",
        "Ouche Nanon",
        "La Grange des Copains",
    ]

    for supplier in suppliers:

        manager.create_supplier(
            supplier
        )

    print()
    print(
        "===== SUPPLIERS ====="
    )
    print()

    for supplier in (
        manager.list_suppliers()
    ):

        print(supplier)

    print()


if __name__ == "__main__":
    main()