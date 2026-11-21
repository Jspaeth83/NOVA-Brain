from pathlib import Path

from backend.storage.vault.document_metadata_extractor import (
    DocumentMetadataExtractor,
)
from backend.storage.vault.document_registry import (
    DocumentRegistry,
)


def main():

    registry = (
        DocumentRegistry()
    )

    extractor = (
        DocumentMetadataExtractor()
    )

    supplier_folder = Path(
        r"C:\Users\jerom\OneDrive\Desktop\NOVA TEST\GSA"
    )

    for pdf in supplier_folder.glob(
        "*.pdf"
    ):

        metadata = (
            extractor.build_metadata(
                str(pdf)
            )
        )

        registry.register_document(
            metadata
        )

    print()
    print(
        "===== REGISTRY ====="
    )
    print()

    print(
        f"Documents enregistrés : "
        f"{registry.count_documents()}"
    )

    print()

    for (
        document_hash,
        metadata,
    ) in (
        registry.get_all_documents()
        .items()
    ):

        print(
            metadata["filename"]
        )

    print()


if __name__ == "__main__":
    main()