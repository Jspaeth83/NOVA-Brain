from backend.storage.vault.document_registry import (
    DocumentRegistry,
)
from backend.storage.vault.supplier_intake_manager import (
    SupplierIntakeManager,
)
from backend.storage.vault.supplier_profile_builder import (
    SupplierProfileBuilder,
)
from backend.storage.vault.supplier_knowledge_builder import (
    SupplierKnowledgeBuilder,
)


def main():

    intake = (
        SupplierIntakeManager()
    )

    profile_builder = (
        SupplierProfileBuilder()
    )

    registry = (
        DocumentRegistry()
    )

    knowledge_builder = (
        SupplierKnowledgeBuilder()
    )

    supplier_data = (
        intake.scan_supplier_folder(
            r"C:\Users\jerom\OneDrive\Desktop\NOVA TEST\GSA"
        )
    )

    profile = (
        profile_builder.build_profile(
            supplier_data
        )
    )

    knowledge = (
        knowledge_builder.build(
            profile,
            registry.get_all_documents(),
        )
    )

    print()
    print(
        "===== SUPPLIER KNOWLEDGE ====="
    )
    print()

    for key, value in (
        knowledge.items()
    ):

        print(
            f"{key} : {value}"
        )

    print()


if __name__ == "__main__":
    main()