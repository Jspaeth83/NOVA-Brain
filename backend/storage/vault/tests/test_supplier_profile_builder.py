from backend.storage.vault.supplier_intake_manager import (
    SupplierIntakeManager,
)
from backend.storage.vault.supplier_profile_builder import (
    SupplierProfileBuilder,
)


def main():

    intake = (
        SupplierIntakeManager()
    )

    profile_builder = (
        SupplierProfileBuilder()
    )

    supplier_data = (
        intake.scan_supplier_folder(
            r"C:\Users\jerom\OneDrive\Desktop\NOVA TEST\GSA"
        )
    )

    profile = (
        profile_builder
        .build_profile(
            supplier_data
        )
    )

    print()
    print(
        "===== SUPPLIER PROFILE ====="
    )
    print()

    for key, value in (
        profile.items()
    ):

        print(
            f"{key} : {value}"
        )

    print()


if __name__ == "__main__":
    main()