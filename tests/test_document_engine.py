import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(
    0,
    str(ROOT),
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
            "./vault"
        )
    )

    print()
    print("=" * 80)
    print(
        f"Documents analysés : {len(documents)}"
    )
    print("=" * 80)

    for document in documents[:10]:

        print()

        print(
            f"Document : {document.record.document}"
        )

        print(
            f"Extension : {document.record.extension}"
        )

        print(
            f"Fournisseur : {document.record.supplier}"
        )

        print(
            f"Domaine : {document.record.domain}"
        )

        print(
            f"Mots : {document.word_count}"
        )

        print("-" * 80)


if __name__ == "__main__":

    main()