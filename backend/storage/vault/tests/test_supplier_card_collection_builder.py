from backend.storage.vault.supplier_card_collection_builder import (
    SupplierCardCollectionBuilder,
)


def main():

    builder = (
        SupplierCardCollectionBuilder()
    )

    card = (
        builder.build_supplier_card(
            supplier_name="GSA",
            supplier_folder=(
                r"C:\Users\jerom\OneDrive\Desktop\NOVA TEST\GSA"
            ),
        )
    )

    print()
    print(
        "===== SUPPLIER COLLECTION CARD ====="
    )
    print()

    for key, value in (
        card.items()
    ):

        print(
            f"{key} : {value}"
        )

    print()


if __name__ == "__main__":
    main()