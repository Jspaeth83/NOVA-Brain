from backend.storage.vault.supplier_card_factory import (
    SupplierCardFactory,
)


def main():

    factory = (
        SupplierCardFactory()
    )

    card = (
        factory.build_from_pdf(
            supplier_name="GSA",
            pdf_path=(
                r"C:\Users\jerom\OneDrive\Desktop\NOVA TEST\GSA\Saint-Pourçain 2025.pdf"
            ),
        )
    )

    print()
    print(
        "===== FACTORY CARD ====="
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