from backend.storage.vault.supplier_discovery_pipeline import (
    SupplierDiscoveryPipeline,
)


def main():

    pipeline = (
        SupplierDiscoveryPipeline()
    )

    results = (
        pipeline.discover(
            supplier_name="GSA",
            supplier_folder=(
                r"C:\Users\jerom\OneDrive\Desktop\NOVA TEST\GSA"
            ),
        )
    )

    print()
    print(
        "===== SUPPLIER DISCOVERY ====="
    )
    print()

    print(
        f"Supplier : "
        f"{results['supplier']}"
    )

    print(
        f"PDF : "
        f"{results['pdf_count']}"
    )

    print(
        f"Products : "
        f"{results['products_count']}"
    )

    print()

    for product in (
        results["products"]
    ):

        print(product)

    print()


if __name__ == "__main__":
    main()