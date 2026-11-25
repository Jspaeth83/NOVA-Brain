from backend.core.memory.business_entity_pipeline import (
    BusinessEntityPipeline,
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
        BusinessEntityPipeline()
    )

    registry = (
        pipeline.process(
            documents
        )
    )

    print()
    print(
        "===== BUSINESS ENTITY PIPELINE ====="
    )
    print()

    print(
        f"Entities : {registry.count()}"
    )

    print(
        registry.summary()
    )

    print()


if __name__ == "__main__":
    main()