from backend.storage.vault.document_classifier import (
    DocumentClassifier,
)


def main():

    classifier = (
        DocumentClassifier()
    )

    files = [
        "Tarif_GSA_2026.xlsx",
        "Promotion_Noel.pdf",
        "Mandat_GSA.pdf",
        "Catalogue_2026.pdf",
        "Presentation_Gamme.pptx",
        "Burgondie_2026.pdf",
        "Saint-Pourcain_2025.pdf",
    ]

    print()
    print(
        "===== CLASSIFIER ====="
    )
    print()

    for file in files:

        category = (
            classifier.classify(
                file
            )
        )

        print(
            f"{file} -> {category}"
        )

    print()


if __name__ == "__main__":
    main()