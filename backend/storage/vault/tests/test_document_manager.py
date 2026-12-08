from pathlib import Path

from backend.storage.vault.document_manager import (
    DocumentManager,
)


def main():

    manager = DocumentManager()

    supplier_path = Path(
        "vault/Suppliers/GSA"
    )

    documents = (
        manager.get_documents(
            supplier_path
        )
    )

    print()
    print(
        "===== DOCUMENTS ====="
    )
    print()

    for document in documents:

        print(
            document["name"]
        )

    print()


if __name__ == "__main__":
    main()