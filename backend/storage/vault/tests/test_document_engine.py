from backend.storage.documents.document_intelligence_engine import (
    DocumentIntelligenceEngine,
)


engine = DocumentIntelligenceEngine()

documents = engine.analyze_directory(
    "./vault"
)

print(
    f"Documents analysés : {len(documents)}"
)

for document in documents[:10]:

    print("-" * 80)

    print(
        document.record.document
    )

    print(
        document.record.extension
    )

    print(
        document.record.supplier
    )

    print(
        document.record.domain
    )

    print(
        document.word_count
    )