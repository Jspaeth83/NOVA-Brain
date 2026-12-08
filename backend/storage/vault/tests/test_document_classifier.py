from backend.storage.vault.document_classifier import (
    DocumentClassifier,
)


def main():

    classifier = (
        DocumentClassifier()
    )

    samples = [

        "Tarif GSA 2027.pdf",

        "Catalogue Sir Chill.pdf",

        "Contrat Cadre Leclerc.pdf",

        "Facture 2026-145.pdf",

        "Commande Carrefour.xlsx",

        "Offre Printemps.pdf",

    ]

    print()
    print(
        "===== DOCUMENT CLASSIFIER ====="
    )
    print()

    for sample in samples:

        document_type = (
            classifier.classify(
                sample
            )
        )

        print(
            f"{sample}"
            f" -> "
            f"{document_type}"
        )

    print()


if __name__ == "__main__":
    main()