from backend.storage.documents.document_intelligence_engine import (
    DocumentIntelligenceEngine,
)

from backend.core.memory.supplier_registry_builder import (
    SupplierRegistryBuilder,
)


def main():

    engine = DocumentIntelligenceEngine()

    documents = engine.analyze_directory(
        "vault"
    )

    registry = SupplierRegistryBuilder()

    suppliers = registry.build(
        documents
    )

    print()
    print("===== SUPPLIER REGISTRY =====")
    print()

    print(
        f"Suppliers found : {len(suppliers)}"
    )

    for supplier in suppliers:
        print(
            f"- {supplier}"
        )

    print()


if __name__ == "__main__":
    main()