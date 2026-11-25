from backend.core.memory.document_classification_pipeline import (
    DocumentClassificationPipeline,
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
        DocumentClassificationPipeline()
    )

    registry = (
        pipeline.classify(
            documents
        )
    )

    print()
    print(
        "===== DOCUMENT CLASSIFICATION ====="
    )
    print()

    print(
        f"Documents analysés : {registry.total_count()}"
    )

    print(
        registry.summary()
    )

    print()


if __name__ == "__main__":
    main()