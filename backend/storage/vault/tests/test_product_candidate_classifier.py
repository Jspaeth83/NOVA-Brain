from backend.storage.vault.product_candidate_classifier import (
    ProductCandidateClassifier,
)


def main():

    classifier = (
        ProductCandidateClassifier()
    )

    candidates = [
        "Saint-Pourçain Blanc",
        "Saint-Pourçain Rosé",
        "Saint-Pourçain Rouge",
        "Saint-Pourçain AOC",
        "SARL GOUTS ET SAVEURS D'AUJOURD'HUI",
    ]

    print()
    print(
        "===== CANDIDATE CLASSIFIER ====="
    )
    print()

    for candidate in candidates:

        category = (
            classifier.classify(
                candidate
            )
        )

        print(
            f"{candidate} -> {category}"
        )

    print()


if __name__ == "__main__":
    main()