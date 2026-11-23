from backend.storage.vault.supplier_intake_manager import (
    SupplierIntakeManager,
)


def main():

    manager = (
        SupplierIntakeManager()
    )

    result = (
        manager.scan_supplier_folder(
            r"C:\Users\jerom\OneDrive\Desktop\NOVA TEST\GSA"
        )
    )

    print()
    print(
        "===== SUPPLIER INTAKE ====="
    )
    print()

    print(
        f"Supplier : "
        f"{result['supplier']}"
    )

    print(
        f"Documents : "
        f"{result['documents_count']}"
    )

    print()

    for document in (
        result["documents"]
    ):

        print(
            document["name"]
        )

    print()


if __name__ == "__main__":
    main()