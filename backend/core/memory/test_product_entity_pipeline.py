from backend.core.memory.product_entity_pipeline import (
    ProductEntityPipeline,
)

from backend.storage.documents.document_intelligence_engine import (
    DocumentIntelligenceEngine,
)


def main():

    engine = (
        DocumentIntelligenceEngine()
    )

    documents = (
        engine.analyze_directory(
            "vault"
        )
    )

    pipeline = (
        ProductEntityPipeline()
    )

    registry = (
        pipeline.process(
            documents
        )
    )

    print()
    print(
        "===== PRODUCT ENTITY PIPELINE ====="
    )
    print()

    print(
        f"Products : {registry.count()}"
    )

    print()

    for product in registry.all()[:20]:

        print(
            product.name
        )

    print()


if __name__ == "__main__":
    main()