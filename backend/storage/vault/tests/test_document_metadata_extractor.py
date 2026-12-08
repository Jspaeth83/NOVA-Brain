from pathlib import Path

from backend.storage.vault.document_metadata_extractor import (
    DocumentMetadataExtractor,
)


def main():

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

        print()
        print(
            f"Document : "
            f"{metadata['filename']}"
        )

        print(
            f"Extension : "
            f"{metadata['extension']}"
        )

        print(
            f"Taille : "
            f"{metadata['size']}"
        )

        print(
            f"Hash : "
            f"{metadata['hash'][:24]}..."
        )

    print()


if __name__ == "__main__":
    main()