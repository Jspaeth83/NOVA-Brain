from backend.storage.vault.supplier_product_importer import (
    SupplierProductImporter,
)


def main():

    importer = (
        SupplierProductImporter()
    )

    products = (
        importer.import_supplier(
            supplier_name="GSA",
            supplier_folder=(
                r"C:\Users\jerom\OneDrive\Desktop\NOVA TEST\GSA"
            ),
        )
    )

    print()
    print(
        "===== SUPPLIER PRODUCT IMPORT ====="
    )
    print()

    print(
        f"Produits détectés : "
        f"{len(products)}"
    )

    print()

    for product in products:

        print(product)

    print()


if __name__ == "__main__":
    main()