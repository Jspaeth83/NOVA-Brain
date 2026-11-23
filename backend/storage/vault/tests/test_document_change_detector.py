from pathlib import Path

from backend.storage.vault.document_change_detector import (
    DocumentChangeDetector,
)
from backend.storage.vault.document_metadata_extractor import (
    DocumentMetadataExtractor,
)
from backend.storage.vault.document_registry import (
    DocumentRegistry,
)


def main():

    detector = (
        DocumentChangeDetector()
    )

    registry = (
        DocumentRegistry()
    )

    extractor = (
        DocumentMetadataExtractor()
    )

    pdf_file = Path(
        r"C:\Users\jerom\OneDrive\Desktop\NOVA TEST\GSA\Saint-Pourçain 2025.pdf"
    )

    metadata = (
        extractor.build_metadata(
            str(pdf_file)
        )
    )

    result = (
        detector.is_new_document(
            metadata["hash"],
            registry,
        )
    )

    print()
    print(
        "===== CHANGE DETECTOR ====="
    )
    print()

    print(
        f"Is new document : "
        f"{result}"
    )

    print()


if __name__ == "__main__":
    main()