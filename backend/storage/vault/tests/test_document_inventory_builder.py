from backend.storage.vault.document_inventory_builder import (
    DocumentInventoryBuilder,
)


def main():

    builder = (
        DocumentInventoryBuilder()
    )

    inventory = (
        builder.build(
            r"C:\Users\jerom\OneDrive\Desktop\NOVA TEST"
        )
    )

    print()
    print(
        "===== DOCUMENT INVENTORY ====="
    )
    print()

    for item in inventory:

        print(
            item
        )

    print()


if __name__ == "__main__":
    main()